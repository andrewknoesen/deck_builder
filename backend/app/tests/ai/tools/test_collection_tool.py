from types import SimpleNamespace
from unittest.mock import patch

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.ai.tools import collection as collection_module
from app.ai.tools.collection import search_owned_cards, search_owned_cards_semantic
from app.models.card import Card
from app.models.collection import CollectionCard
from app.models.user import User


class _SessionCtx:
    """Wraps an already-open test AsyncSession as an async context manager,
    matching get_tool_session()'s real return shape."""

    def __init__(self, session: AsyncSession):
        self._session = session

    async def __aenter__(self) -> AsyncSession:
        return self._session

    async def __aexit__(self, *exc: object) -> bool:
        return False


def _tool_context(user_id: int) -> SimpleNamespace:
    return SimpleNamespace(session=SimpleNamespace(user_id=str(user_id)))


async def _seed_owned_bolt(db_session: AsyncSession, user_id: int, quantity: int = 2):
    db_session.add(
        User(id=user_id, email=f"u{user_id}@example.com", google_sub=f"sub{user_id}")
    )
    db_session.add(
        Card(
            id="lightning-bolt",
            name="Lightning Bolt",
            mana_cost="{R}",
            type_line="Instant",
            oracle_text="Lightning Bolt deals 3 damage to any target.",
            legalities={"modern": "legal"},
        )
    )
    db_session.add(
        CollectionCard(user_id=user_id, card_id="lightning-bolt", quantity=quantity)
    )
    await db_session.commit()


@pytest.mark.asyncio
async def test_search_owned_cards_finds_owned_match(db_session) -> None:
    await _seed_owned_bolt(db_session, user_id=1, quantity=3)

    with patch.object(
        collection_module, "get_tool_session", lambda: _SessionCtx(db_session)
    ):
        result = await search_owned_cards(
            "bolt", format="modern", tool_context=_tool_context(1)
        )

    assert "Lightning Bolt" in result
    assert "Owned: 3x" in result
    assert "Legality (modern): legal" in result
    assert "Price" not in result


@pytest.mark.asyncio
async def test_search_owned_cards_scopes_to_user(db_session) -> None:
    await _seed_owned_bolt(db_session, user_id=1, quantity=3)

    with patch.object(
        collection_module, "get_tool_session", lambda: _SessionCtx(db_session)
    ):
        result = await search_owned_cards("bolt", tool_context=_tool_context(2))

    assert "No owned cards found matching query: bolt" == result


@pytest.mark.asyncio
async def test_search_owned_cards_no_match(db_session) -> None:
    await _seed_owned_bolt(db_session, user_id=1, quantity=1)

    with patch.object(
        collection_module, "get_tool_session", lambda: _SessionCtx(db_session)
    ):
        result = await search_owned_cards(
            "nonexistent-xyz", tool_context=_tool_context(1)
        )

    assert result == "No owned cards found matching query: nonexistent-xyz"


@pytest.mark.asyncio
async def test_search_owned_cards_semantic_joins_vector_hits_against_collection(
    db_session,
) -> None:
    await _seed_owned_bolt(db_session, user_id=1, quantity=5)

    docs = ["Lightning Bolt\nInstant\nLightning Bolt deals 3 damage to any target."]
    with (
        patch.object(collection_module.card_rag, "query", return_value=docs),
        patch.object(
            collection_module, "get_tool_session", lambda: _SessionCtx(db_session)
        ),
    ):
        result = await search_owned_cards_semantic(
            "burn spell", tool_context=_tool_context(1)
        )

    assert "Lightning Bolt" in result
    assert "Owned: 5x" in result
    assert "Legality (modern): legal" not in result  # format not passed


@pytest.mark.asyncio
async def test_search_owned_cards_semantic_no_vector_hits(db_session) -> None:
    with patch.object(collection_module.card_rag, "query", return_value=[]):
        result = await search_owned_cards_semantic(
            "nonexistent synergy", tool_context=_tool_context(1)
        )

    assert result == "No owned cards found matching query: nonexistent synergy"


@pytest.mark.asyncio
async def test_search_owned_cards_semantic_vector_hit_not_owned(db_session) -> None:
    await _seed_owned_bolt(db_session, user_id=1, quantity=1)

    docs = ["Some Other Card\nCreature\nDoes something else entirely."]
    with (
        patch.object(collection_module.card_rag, "query", return_value=docs),
        patch.object(
            collection_module, "get_tool_session", lambda: _SessionCtx(db_session)
        ),
    ):
        result = await search_owned_cards_semantic(
            "something", tool_context=_tool_context(1)
        )

    assert result == "No owned cards found matching query: something"
