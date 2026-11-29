from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlmodel import col, select

from app.ai.agents.tag_describer.tag_describer_agent import describe_tag
from app.ai.ingestion.theme_classification import classify_tag, upsert_tag_seed
from app.api.deps import get_current_user
from app.core.db import get_db
from app.models.card import Card
from app.models.labels import CardTheme, Tag
from app.models.user import User
from app.schemas.tags import (
    TagCardPublic,
    TagProposeRequest,
    TagProposeResponse,
    TagPublic,
)

router = APIRouter()


@router.get("/", response_model=list[TagPublic])
async def list_tags(db: AsyncSession = Depends(get_db)):
    """All tags."""
    result = await db.execute(select(Tag))
    return result.scalars().all()


@router.get("/{name}/cards", response_model=list[TagCardPublic])
async def get_tag_cards(name: str, db: AsyncSession = Depends(get_db)):
    """
    Cards matching a tag: join CardTheme -> Card, deduped to one
    representative printing per name (same func.min(Card.id)-grouped-by-name
    pattern as app/api/routes/cards.py's local_search_cards), ordered by
    distance ascending (closest match first).
    """
    matching_ids = (
        select(func.min(Card.id))
        .join(CardTheme, CardTheme.card_name == Card.name)
        .where(CardTheme.tag_name == name)
        .group_by(col(Card.name))
    )
    result = await db.execute(
        select(Card, CardTheme.distance)
        .join(CardTheme, CardTheme.card_name == Card.name)
        .where(col(Card.id).in_(matching_ids), CardTheme.tag_name == name)
        .order_by(col(CardTheme.distance).asc())
    )
    return [
        TagCardPublic(**card.model_dump(), distance=distance)
        for card, distance in result.all()
    ]


@router.post("/propose", response_model=TagProposeResponse)
async def propose_tag(
    request: TagProposeRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Case-insensitive check against existing tags first -- idempotent, so
    search and propose collapse into one safe call. If found, returns the
    existing row unchanged (no describer-agent call, no re-classification).
    If not, generates a description via tag_describer_agent, inserts the Tag
    row, embeds it into theme_seeds, and classifies it against mtg_cards.
    """
    result = await db.execute(
        select(Tag).where(func.lower(col(Tag.name)) == request.name.lower())
    )
    existing = result.scalar_one_or_none()
    if existing:
        count_result = await db.execute(
            select(func.count())
            .select_from(CardTheme)
            .where(CardTheme.tag_name == existing.name)
        )
        return TagProposeResponse(
            name=existing.name,
            description=existing.description,
            matched_card_count=count_result.scalar_one(),
        )

    result = await db.execute(select(Tag))
    existing_tags = list(result.scalars().all())
    description = await describe_tag(request.name, existing_tags)

    tag = Tag(name=request.name, description=description)
    db.add(tag)
    await db.commit()
    await db.refresh(tag)

    upsert_tag_seed(tag)
    matched_card_count = await classify_tag(tag, db)

    return TagProposeResponse(
        name=tag.name,
        description=tag.description,
        matched_card_count=matched_card_count,
    )
