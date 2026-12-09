from collections import Counter

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from sqlmodel import select

from app.ai.agents.deck_advisor.deck_advisor_agent import deck_advisor_agent
from app.ai.agents.factory import run_agent
from app.ai.agents.primer.primer_agent import primer_agent
from app.ai.agents.rules.rules_agent import rules_agent
from app.api.deps import get_current_user
from app.core.db import get_db
from app.models.deck import Deck, DeckCard
from app.models.user import User
from app.schemas.ai import (
    ChatRequest,
    ChatResponse,
    PrimerRequest,
    PrimerResponse,
    SuggestCardRequest,
    SuggestCardResponse,
)
from app.services.stats import calculate_stats

router = APIRouter()


def _build_deck_context(deck: Deck, stats: dict, query: str) -> str:
    main_cards = [dc for dc in deck.cards if dc.board == "main" and dc.card]

    # Full details for every card already in the deck, straight from data this app
    # already synced from Scryfall (no extra query/network call) — this is what lets
    # the agent skip a search_cards round trip for cards it's already been given.
    fmt_key = (deck.format or "").lower()
    card_lines = []
    for dc in main_cards:
        card = dc.card
        line = f"{dc.quantity}x {card.name} {card.mana_cost or ''} — {card.type_line or ''}".strip()
        if fmt_key:
            legality = (card.legalities or {}).get(fmt_key, "unknown")
            line += f" [{deck.format} legality: {legality}]"
        card_lines.append(line)

    curve = stats.get("mana_curve", {})
    curve_line = ", ".join(f"{k}: {v}" for k, v in curve.items())

    color_stats = stats.get("color_stats") or {}
    color_lines = "\n".join(
        f"- {c}: {s['pips']} pips, {s['sources']} sources "
        f"(recommend {s['recommended_sources']})"
        for c, s in color_stats.items()
    )

    recs = stats.get("recommendations") or {}

    return f"""Deck: {deck.title}
Format: {deck.format or "Unknown"}

Current cards ({stats.get("total_cards", 0)} total):
{chr(10).join(card_lines) or "(empty)"}

Mana curve (by CMC): {curve_line}
Average CMC: {stats.get("average_cmc")}
Land count recommendation: {recs.get("land_count")} ({recs.get("reasoning")})

Color stats:
{color_lines or "(none)"}

User request: {query}"""


# Every MTG format we support caps main-board size well under this (Commander's
# singleton 100 is the largest); this is a defensive ceiling, not an expected case,
# so an unexpected oversized deck degrades to a truncated primer instead of an
# unbounded prompt.
_MAX_ORACLE_TEXT_CARDS = 150


def _build_primer_context(deck: Deck, stats: dict) -> str:
    main_cards = [dc for dc in deck.cards if dc.board == "main" and dc.card]

    category_counts: Counter[str] = Counter()
    card_lines = []
    oracle_lines = []
    for dc in main_cards:
        card = dc.card
        category_counts[dc.category] += dc.quantity
        card_lines.append(
            f"{dc.quantity}x {card.name} {card.mana_cost or ''} — "
            f"{card.type_line or ''} [{dc.category}]".strip()
        )
        if (
            "Land" not in (card.type_line or "")
            and card.oracle_text
            and len(oracle_lines) < _MAX_ORACLE_TEXT_CARDS
        ):
            oracle_lines.append(f"{card.name}: {card.oracle_text}")

    category_line = ", ".join(
        f"{cat}: {count}" for cat, count in category_counts.items()
    )

    curve = stats.get("mana_curve", {})
    curve_line = ", ".join(f"{k}: {v}" for k, v in curve.items())

    color_stats = stats.get("color_stats") or {}
    color_lines = "\n".join(
        f"- {c}: {s['pips']} pips, {s['sources']} sources"
        for c, s in color_stats.items()
    )

    return f"""Deck: {deck.title}
Format: {deck.format or "Unknown"}

Current cards ({stats.get("total_cards", 0)} total):
{chr(10).join(card_lines) or "(empty)"}

Category breakdown: {category_line or "(none)"}

Mana curve (by CMC): {curve_line}
Average CMC: {stats.get("average_cmc")}

Color stats:
{color_lines or "(none)"}

Oracle text for non-land cards:
{chr(10).join(oracle_lines) or "(none)"}

Write a short strategy primer for this deck."""


@router.post("/primer", response_model=PrimerResponse)
async def generate_primer(
    request: PrimerRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Generate a short prose strategy primer for a specific deck.
    """
    result = await db.execute(
        select(Deck)
        .where(Deck.id == request.deck_id)
        .options(selectinload(Deck.cards).selectinload(DeckCard.card))  # type: ignore[arg-type]
    )
    deck = result.scalar_one_or_none()
    if not deck:
        raise HTTPException(status_code=404, detail="Deck not found")
    if deck.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")

    stats = calculate_stats(deck)
    context = _build_primer_context(deck, stats)

    final_text = await run_agent(
        primer_agent, context, user_id=str(current_user.id)
    )

    return PrimerResponse(response=final_text)


@router.post("/suggest", response_model=SuggestCardResponse)
async def suggest_cards(
    request: SuggestCardRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Get card suggestions for a specific deck from the Deck Advisor agent.
    """
    result = await db.execute(
        select(Deck)
        .where(Deck.id == request.deck_id)
        .options(selectinload(Deck.cards).selectinload(DeckCard.card))  # type: ignore[arg-type]
    )
    deck = result.scalar_one_or_none()
    if not deck:
        raise HTTPException(status_code=404, detail="Deck not found")
    if deck.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")

    stats = calculate_stats(deck)
    context = _build_deck_context(deck, stats, request.query)

    final_text = await run_agent(
        deck_advisor_agent, context, user_id=str(current_user.id)
    )

    return SuggestCardResponse(response=final_text)


def _build_chat_message(request: ChatRequest) -> str:
    if not request.context_cards:
        return request.message
    board = ", ".join(request.context_cards)
    return f"Current board context: {board}\n\n{request.message}"


@router.post("/chat", response_model=ChatResponse)
async def chat_assistant(request: ChatRequest):
    """
    Chat with the Rules Agent.
    """
    final_text = await run_agent(
        rules_agent, _build_chat_message(request), user_id="api-user"
    )

    return ChatResponse(response=final_text)
