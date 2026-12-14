from unittest.mock import AsyncMock, patch

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.ai.tools import cards as cards_module
from app.ai.tools.cards import (
    _card_to_dict,
    _format_card,
    search_cards,
    search_cards_semantic,
)
from app.models.card import Card
from app.services.scryfall import ScryfallService


class _SessionCtx:
    """Wraps an already-open test AsyncSession as an async context manager,
    matching get_tool_session()'s real return shape."""

    def __init__(self, session: AsyncSession):
        self._session = session

    async def __aenter__(self) -> AsyncSession:
        return self._session

    async def __aexit__(self, *exc: object) -> bool:
        return False


@pytest.mark.asyncio
async def test_search_cards_formats_results_with_legality(db_session) -> None:
    mock_response = {
        "data": [
            {
                "name": "Lightning Bolt",
                "mana_cost": "{R}",
                "type_line": "Instant",
                "oracle_text": "Lightning Bolt deals 3 damage to any target.",
                "legalities": {"modern": "legal", "standard": "not_legal"},
            }
        ]
    }
    with patch.object(
        cards_module, "get_tool_session", lambda: _SessionCtx(db_session)
    ), patch.object(
        ScryfallService, "search_cards", new=AsyncMock(return_value=mock_response)
    ):
        result = await search_cards("bolt", format="modern")

    assert "Lightning Bolt" in result
    assert "3 damage" in result
    assert "Legality (modern): legal" in result


@pytest.mark.asyncio
async def test_search_cards_no_results(db_session) -> None:
    with patch.object(
        cards_module, "get_tool_session", lambda: _SessionCtx(db_session)
    ), patch.object(
        ScryfallService, "search_cards", new=AsyncMock(return_value={"data": []})
    ):
        result = await search_cards("nonexistent-card-xyz")

    assert "No cards found" in result


@pytest.mark.asyncio
async def test_search_cards_without_format_omits_legality(db_session) -> None:
    mock_response = {
        "data": [
            {
                "name": "Sol Ring",
                "mana_cost": "{1}",
                "type_line": "Artifact",
                "oracle_text": "Add {2}.",
                "legalities": {"commander": "legal"},
            }
        ]
    }
    with patch.object(
        cards_module, "get_tool_session", lambda: _SessionCtx(db_session)
    ), patch.object(
        ScryfallService, "search_cards", new=AsyncMock(return_value=mock_response)
    ):
        result = await search_cards("sol ring")

    assert "Sol Ring" in result
    assert "Legality" not in result


@pytest.mark.asyncio
async def test_search_cards_hits_local_cache_before_scryfall(db_session) -> None:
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
    await db_session.commit()

    with patch.object(
        cards_module, "get_tool_session", lambda: _SessionCtx(db_session)
    ), patch.object(
        ScryfallService,
        "search_cards",
        new=AsyncMock(side_effect=AssertionError("should not hit Scryfall")),
    ):
        result = await search_cards("bolt", format="modern")

    assert "Lightning Bolt" in result
    assert "Legality (modern): legal" in result


@pytest.mark.asyncio
async def test_search_cards_falls_back_to_scryfall_when_local_cache_misses(
    db_session,
) -> None:
    mock_response = {
        "data": [
            {
                "name": "Sol Ring",
                "mana_cost": "{1}",
                "type_line": "Artifact",
                "oracle_text": "Add {2}.",
                "legalities": {"commander": "legal"},
            }
        ]
    }
    with patch.object(
        cards_module, "get_tool_session", lambda: _SessionCtx(db_session)
    ), patch.object(
        ScryfallService, "search_cards", new=AsyncMock(return_value=mock_response)
    ):
        result = await search_cards("sol ring")

    assert "Sol Ring" in result


@pytest.mark.asyncio
async def test_search_cards_with_operator_syntax_skips_local_cache(db_session) -> None:
    db_session.add(
        Card(id="lightning-bolt", name="Lightning Bolt", legalities={"modern": "legal"})
    )
    await db_session.commit()

    mock_response = {"data": [{"name": "Some Red Creature", "type_line": "Creature"}]}
    with patch.object(
        cards_module, "get_tool_session", lambda: _SessionCtx(db_session)
    ), patch.object(
        ScryfallService, "search_cards", new=AsyncMock(return_value=mock_response)
    ) as mock_search:
        result = await search_cards("t:creature c:red")

    mock_search.assert_awaited_once()
    assert "Some Red Creature" in result


@pytest.mark.asyncio
async def test_search_cards_semantic_formats_results_without_legality() -> None:
    docs = [
        "Shattergang Brothers\nLegendary Creature — Human Shaman\n"
        "Sacrifice an artifact, creature, or enchantment: Each opponent "
        "sacrifices a permanent of the same type.",
        "Nihil Spellbomb\nArtifact\nWhen Nihil Spellbomb enters the "
        "battlefield, draw a card.",
    ]
    with patch.object(cards_module.card_rag, "query", return_value=docs) as mock_query:
        result = await search_cards_semantic(
            "cards that punish artifacts leaving the battlefield", k=2
        )

    mock_query.assert_called_once_with(
        "cards that punish artifacts leaving the battlefield", k=2
    )
    assert "Shattergang Brothers" in result
    assert "Nihil Spellbomb" in result
    assert "Each opponent" in result
    assert "Legality" not in result


@pytest.mark.asyncio
async def test_search_cards_semantic_no_results() -> None:
    with patch.object(cards_module.card_rag, "query", return_value=[]):
        result = await search_cards_semantic("nonexistent synergy query xyz")

    assert "No cards found" in result


def test_format_card_legality_lookup_is_case_insensitive() -> None:
    # Real callers (e.g. deck_advisor_agent's context) pass the deck's format
    # as typed/stored (e.g. "Modern"), while Scryfall's legalities dict keys
    # are always lowercase -- this must not silently fall through to
    # "not_legal" just because of casing.
    card = {"name": "Lightning Bolt", "legalities": {"modern": "legal"}}
    result = _format_card(card, format="Modern")
    assert "Legality (Modern): legal" in result


def test_format_card_shows_price_when_present() -> None:
    card = {
        "name": "Sol Ring",
        "mana_cost": "{1}",
        "type_line": "Artifact",
        "oracle_text": "Add {2}.",
        "prices": {"usd": "1.50", "usd_foil": "5.00"},
    }
    result = _format_card(card, format=None)
    assert "Price (USD): 1.50" in result


def test_format_card_shows_unknown_price_when_usd_missing() -> None:
    card = {
        "name": "Sol Ring",
        "prices": {"usd": None, "usd_foil": "5.00"},
    }
    result = _format_card(card, format=None)
    assert "Price (USD): unknown" in result


def test_format_card_omits_price_line_when_no_prices_key() -> None:
    card = {"name": "Sol Ring", "mana_cost": "{1}", "type_line": "Artifact"}
    result = _format_card(card, format=None)
    assert "Price" not in result


def test_card_to_dict_includes_prices_field() -> None:
    card = Card(
        id="sol-ring",
        name="Sol Ring",
        prices={"usd": "1.50", "usd_foil": None},
    )
    result = _card_to_dict(card)
    assert result["prices"] == {"usd": "1.50", "usd_foil": None}
