from google.adk.tools import ToolContext
from sqlmodel import col, select

from app.ai.rag.cards import card_rag
from app.ai.tools.cards import _card_to_dict, _doc_to_card, _format_card
from app.ai.tools.db import get_tool_session
from app.core.logging import logger
from app.models.card import Card
from app.models.collection import CollectionCard

_NOT_FOUND = "No owned cards found matching query: {query}"


def _owned_dict(card: Card, quantity: int) -> dict:
    """_card_to_dict plus quantity_owned, with price stripped -- owned cards
    are already free to the user, so unlike search_cards/search_cards_semantic
    there's no purchase decision for price to inform here."""
    card_dict = _card_to_dict(card)
    card_dict["prices"] = None
    card_dict["quantity_owned"] = quantity
    return card_dict


async def search_owned_cards(
    query: str, format: str | None = None, *, tool_context: ToolContext
) -> str:
    """
    Searches the CURRENT USER's own card collection by NAME (plain substring
    match only -- unlike 'search_cards' this does NOT understand Scryfall's
    operator syntax like t:/c:/o:, so pass a card name or partial name, not
    a query string). Use this FIRST for any cost-sensitive request (budget,
    "cheapest", "what can I add for free") before 'search_cards', since
    anything found here is already owned and costs nothing to add. For a
    concept/mechanic question instead of a specific card name (e.g. "a cheap
    burn spell", "removal I can add for free"), use
    'search_owned_cards_semantic' instead of this tool. Returns formatted
    results including how many copies are owned. Falls back to 'search_cards'
    (which may require a purchase) only when this returns no matches.
    """
    logger.info(
        f"Tool 'search_owned_cards' called with query={query!r} format={format!r}"
    )
    user_id = int(tool_context.session.user_id)

    async with get_tool_session() as session:
        result = await session.execute(
            select(Card, CollectionCard.quantity)
            .join(CollectionCard, CollectionCard.card_id == Card.id)
            .where(
                CollectionCard.user_id == user_id,
                col(Card.name).ilike(f"%{query}%"),
            )
        )
        rows = result.all()

    if not rows:
        return _NOT_FOUND.format(query=query)

    formatted = [_format_card(_owned_dict(card, qty), format) for card, qty in rows]
    return "\n\n".join(formatted)


async def search_owned_cards_semantic(
    query: str, k: int = 10, *, tool_context: ToolContext
) -> str:
    """
    Finds cards in the CURRENT USER's own collection by what they DO
    semantically (synergy, mechanics, effects) -- e.g. "a cheap burn spell"
    or "removal I already own" -- the owned-collection counterpart to
    'search_cards_semantic'. Use this FIRST for cost-sensitive synergy/
    mechanic questions before 'search_cards_semantic'. Unlike the base
    semantic search, results here include mana cost and legality since
    they're looked up against the real card record, not just the embedded
    text (no price, though -- everything returned here is already owned).
    Falls back to 'search_cards_semantic' only when this returns no matches.
    """
    logger.info(f"Tool 'search_owned_cards_semantic' called with query={query!r} k={k}")
    user_id = int(tool_context.session.user_id)

    docs = card_rag.query(query, k=k)
    if not docs:
        return _NOT_FOUND.format(query=query)

    names = [_doc_to_card(doc)["name"] for doc in docs]

    async with get_tool_session() as session:
        result = await session.execute(
            select(Card, CollectionCard.quantity)
            .join(CollectionCard, CollectionCard.card_id == Card.id)
            .where(
                CollectionCard.user_id == user_id,
                col(Card.name).in_(names),
            )
        )
        rows = result.all()

    if not rows:
        return _NOT_FOUND.format(query=query)

    formatted = [
        _format_card(_owned_dict(card, qty), format=None) for card, qty in rows
    ]
    return "\n\n".join(formatted)
