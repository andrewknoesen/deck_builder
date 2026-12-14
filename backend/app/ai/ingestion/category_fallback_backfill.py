"""
Offline backfill: for every unique card *name* where categorize_card(card) ==
"Other" and category_fallback IS NULL, computes classify_category_fallback
ONCE and fans the result out to every Card row sharing that name. Manual,
rerunnable -- same convention as theme_seed_ingestion.py/scryfall_ingestion.py.
Safe to rerun after a Scryfall bulk refresh adds new cards (only ever touches
rows still NULL).

category_fallback is a property of a card's oracle text/functional role, not
its specific printing -- identical oracle text across reprints always
classifies to the identical category. Classifying one representative row per
name (the same func.min(Card.id)-grouped-by-name pattern
card_embedding_ingestion.py's fetch_unique_cards already uses) and then bulk
writing that result to every row with that name avoids repeating the
classification per printing.

Entry point: `uv run python -m app.ai.ingestion.category_fallback_backfill`.
"""

import asyncio

from sqlalchemy import func, update
from sqlmodel import col, select

from app.ai.tools.db import get_tool_session
from app.core.logging import logger
from app.models.card import Card
from app.models.labels import Category
from app.services.categorize import categorize_card
from app.services.category_fallback import (
    classify_category_fallback,
    get_category_vectors,
)

_COMMIT_EVERY = 500


async def run_backfill() -> int:
    updated_names = 0
    async with get_tool_session() as session:
        result = await session.execute(select(Category))
        category_vectors = get_category_vectors(list(result.scalars().all()))

        # One representative Card per unique name still needing backfill --
        # same func.min(Card.id)-grouped-by-name shape as
        # card_embedding_ingestion.py's fetch_unique_cards.
        unique_ids = (
            select(func.min(Card.id))
            .where(col(Card.category_fallback).is_(None))
            .group_by(col(Card.name))
        )
        result = await session.execute(select(Card).where(col(Card.id).in_(unique_ids)))
        candidates = list(result.scalars().all())
        logger.info(
            f"Found {len(candidates)} unique card names with no category_fallback yet"
        )

        for card in candidates:
            if categorize_card(card) != "Other":
                continue

            category = classify_category_fallback(card, category_vectors)
            await session.execute(
                update(Card)
                .where(
                    col(Card.name) == card.name, col(Card.category_fallback).is_(None)
                )
                .values(category_fallback=category)
            )
            updated_names += 1

            if updated_names % _COMMIT_EVERY == 0:
                await session.commit()
                logger.info(f"Backfilled {updated_names} unique names so far")

        await session.commit()

    logger.info(
        f"Category fallback backfill complete: {updated_names} unique names classified"
    )
    return updated_names


if __name__ == "__main__":
    asyncio.run(run_backfill())
