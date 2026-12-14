from unittest.mock import AsyncMock

import pytest
from httpx import AsyncClient

from app.main import app
from app.models.card import Card
from app.models.user import User
from app.services.scryfall import get_scryfall_service

# Mock data for tests
MOCK_DECK_WITH_STATS = {
    "title": "Stats Test Deck",
    "format": "Commander",
    "user_id": 102,
    "cards": [
        # Land (W)
        {"card_id": "plains-1", "quantity": 10, "board": "main"},
        # Creature (W) - CMC 1
        {"card_id": "creature-w-1", "quantity": 4, "board": "main"},
        # Artifact (C) - Ramp - CMC 2
        {"card_id": "sol-ring", "quantity": 1, "board": "main"},
        # Instant (U) - CMC 3
        {"card_id": "counterspell", "quantity": 4, "board": "main"},
        # Sorcery (R) - CMC 5
        {"card_id": "big-boom", "quantity": 2, "board": "main"},
        # Sideboard Card (Should be ignored)
        {"card_id": "plains-1", "quantity": 5, "board": "side"},
    ],
}


@pytest.fixture
def mock_scryfall():
    mock = AsyncMock()
    # Return empty list to simulate no need to fetch or empty fetch
    mock.get_cards_by_ids.return_value = []
    return mock


@pytest.mark.asyncio
async def test_get_deck_stats(client: AsyncClient, db_session, mock_scryfall):
    app.dependency_overrides[get_scryfall_service] = lambda: mock_scryfall

    # 0. Create User
    user = User(id=102, email="test_stats@example.com", google_sub="substats")
    db_session.add(user)

    # 1. Create Cards in DB
    cards_to_create = [
        Card(
            id="plains-1",
            name="Plains",
            type_line="Basic Land — Plains",
            produced_mana=["W"],
            mana_cost="",
        ),
        Card(
            id="creature-w-1",
            name="White Weenie",
            type_line="Creature",
            mana_cost="{W}",
            produced_mana=[],
        ),
        Card(
            id="sol-ring",
            name="Sol Ring",
            type_line="Artifact",
            mana_cost="{1}",
            oracle_text="Add {2}",
            produced_mana=["C"],
            prices={"usd": "2.00"},
        ),
        Card(
            id="counterspell",
            name="Counterspell",
            type_line="Instant",
            mana_cost="{U}{U}",
            produced_mana=[],
        ),
        Card(
            id="big-boom",
            name="Big Boom",
            type_line="Sorcery",
            mana_cost="{3}{R}{R}",
            produced_mana=[],
        ),
    ]
    for card in cards_to_create:
        db_session.add(card)
    await db_session.commit()

    # 2. Create Deck via API (to ensure relationships are built)
    # We cheat a bit and use the endpoint which handles logic
    resp = await client.post("/api/v1/decks/", json=MOCK_DECK_WITH_STATS)
    assert resp.status_code == 200
    deck_id = resp.json()["id"]

    # 3. Call Stats Endpoint
    stats_resp = await client.get(f"/api/v1/decks/{deck_id}/stats")
    assert stats_resp.status_code == 200
    data = stats_resp.json()

    app.dependency_overrides.clear()

    # 4. Verify Content
    assert data["total_cards"] == 21  # 10+4+1+4+2
    assert (
        data["total_value_usd"] == 2.0
    )  # 1 Sol Ring @ $2.00, everything else unpriced

    # Check Mana Curve
    # 1 CMC: 4 (White Weenie) + 1 (Sol Ring - CMC 1) = 5
    # 2 CMC: 4 (Counterspell) -> Wait, UU is CMC 2
    # 5 CMC: 2 (Big Boom)
    # Lands (0 CMC?) -> Excluded from curve usually or 0. Logic says "non_lands" in service.

    # Let's check the service logic expectations:
    # Sol Ring: {1} -> CMC 1
    # Creature: {W} -> CMC 1
    # Counterspell: {U}{U} -> CMC 2
    # Big Boom: {3}{R}{R} -> CMC 5

    curve = data["mana_curve"]
    assert curve["1"] == 5  # 4 creatures + 1 sol ring
    assert curve["2"] == 4  # 4 counterspells
    assert curve["5"] == 2  # 2 big booms
    assert curve["0"] == 0

    # Check Colors
    colors = data["color_stats"]
    assert colors["W"]["pips"] == 4  # 4 * {W}
    # Sol Ring produced C, Plains produced W.
    # We have 10 Plains -> 10 W sources
    assert colors["W"]["sources"] == 10

    # Check Recommendations
    recs = data["recommendations"]
    assert recs["ramp_count"] == 1  # Sol Ring

    # Check Draw Odds
    odds = data["draw_odds"]
    assert "opening_hand" in odds
    assert "on_curve" in odds


@pytest.mark.asyncio
async def test_get_deck_stats_x_spell_cmc_fix(
    client: AsyncClient, db_session, mock_scryfall
):
    """
    Phase 8: {X} must contribute 0 to mana value, not 1 like other bracket
    symbols — {X}{R} is mana value 1, not 2. Deliberate behavior change from
    the pre-Phase-8 parser, not a regression.
    """
    app.dependency_overrides[get_scryfall_service] = lambda: mock_scryfall

    user = User(id=103, email="test_stats_x@example.com", google_sub="substatsx")
    db_session.add(user)
    db_session.add(
        Card(
            id="x-spell",
            name="X Spell",
            type_line="Sorcery",
            mana_cost="{X}{R}",
            produced_mana=[],
        )
    )
    await db_session.commit()

    resp = await client.post(
        "/api/v1/decks/",
        json={
            "title": "X Spell Deck",
            "user_id": 103,
            "cards": [{"card_id": "x-spell", "quantity": 1, "board": "main"}],
        },
    )
    assert resp.status_code == 200
    deck_id = resp.json()["id"]

    stats_resp = await client.get(f"/api/v1/decks/{deck_id}/stats")
    assert stats_resp.status_code == 200
    data = stats_resp.json()

    app.dependency_overrides.clear()

    assert data["average_cmc"] == 1.0
    assert data["mana_curve"]["1"] == 1
    assert data["mana_curve"]["2"] == 0


@pytest.mark.asyncio
async def test_get_deck_stats_handles_missing_and_bad_prices(
    client: AsyncClient, db_session, mock_scryfall
):
    """
    Cards with prices=None (never re-ingested) or a null/non-numeric `usd`
    value must not crash the stats calculation -- they just contribute 0.
    """
    app.dependency_overrides[get_scryfall_service] = lambda: mock_scryfall

    user = User(
        id=104, email="test_stats_price@example.com", google_sub="substatsprice"
    )
    db_session.add(user)
    db_session.add_all(
        [
            Card(
                id="no-prices",
                name="No Prices Card",
                type_line="Sorcery",
                mana_cost="{1}",
                prices=None,
            ),
            Card(
                id="null-usd",
                name="Null USD Card",
                type_line="Sorcery",
                mana_cost="{1}",
                prices={"usd": None},
            ),
            Card(
                id="priced-card",
                name="Priced Card",
                type_line="Sorcery",
                mana_cost="{1}",
                prices={"usd": "5.00"},
            ),
        ]
    )
    await db_session.commit()

    resp = await client.post(
        "/api/v1/decks/",
        json={
            "title": "Price Edge Case Deck",
            "user_id": 104,
            "cards": [
                {"card_id": "no-prices", "quantity": 1, "board": "main"},
                {"card_id": "null-usd", "quantity": 1, "board": "main"},
                {"card_id": "priced-card", "quantity": 2, "board": "main"},
            ],
        },
    )
    assert resp.status_code == 200
    deck_id = resp.json()["id"]

    stats_resp = await client.get(f"/api/v1/decks/{deck_id}/stats")
    assert stats_resp.status_code == 200
    data = stats_resp.json()

    app.dependency_overrides.clear()

    assert data["total_value_usd"] == 10.0  # only the 2x $5.00 priced card counts
