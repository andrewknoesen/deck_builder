from unittest.mock import AsyncMock

import pytest
from httpx import AsyncClient

from app.core.config import settings
from app.main import app
from app.models.card import Card
from app.models.user import User
from app.services.scryfall import get_scryfall_service


@pytest.fixture(autouse=True)
def mock_scryfall():
    mock = AsyncMock()
    mock.get_cards_by_ids.return_value = []
    app.dependency_overrides[get_scryfall_service] = lambda: mock
    yield mock
    app.dependency_overrides.pop(get_scryfall_service, None)


@pytest.mark.asyncio
async def test_deck_card_category_resolves_per_board(
    client: AsyncClient, db_session
) -> None:
    user = User(email="cat@example.com", google_sub="cat_sub", full_name="Cat User")
    db_session.add(user)
    await db_session.commit()
    await db_session.refresh(user)

    db_session.add_all(
        [
            Card(
                id="sol-ring",
                name="Sol Ring",
                type_line="Artifact",
                oracle_text="{T}: Add {C}{C}.",
            ),
            Card(
                id="forest",
                name="Forest",
                type_line="Basic Land — Forest",
                oracle_text="({T}: Add {G}.)",
            ),
        ]
    )
    await db_session.commit()

    create_res = await client.post(
        f"{settings.API_V1_STR}/decks/",
        json={
            "title": "Category Deck",
            "user_id": user.id,
            "cards": [
                {"card_id": "sol-ring", "quantity": 1, "board": "main"},
                # Non-main boards must still get a real category, not skipped.
                {"card_id": "forest", "quantity": 1, "board": "sideboard-test"},
                {"card_id": "sol-ring", "quantity": 1, "board": "commander"},
            ],
        },
    )
    assert create_res.status_code == 200, create_res.json()
    cards_by_board = {c["board"]: c for c in create_res.json()["cards"]}
    assert cards_by_board["main"]["category"] == "Ramp"
    assert cards_by_board["sideboard-test"]["category"] == "Land"
    assert cards_by_board["commander"]["category"] == "Ramp"


@pytest.mark.asyncio
async def test_category_override_persists_and_wins_over_heuristic(
    client: AsyncClient, db_session
) -> None:
    user = User(email="cat2@example.com", google_sub="cat2_sub", full_name="Cat User 2")
    db_session.add(user)
    await db_session.commit()
    await db_session.refresh(user)

    db_session.add(
        Card(
            id="sol-ring",
            name="Sol Ring",
            type_line="Artifact",
            oracle_text="{T}: Add {C}{C}.",
        )
    )
    await db_session.commit()

    create_res = await client.post(
        f"{settings.API_V1_STR}/decks/",
        json={
            "title": "Override Deck",
            "user_id": user.id,
            "cards": [{"card_id": "sol-ring", "quantity": 1, "board": "main"}],
        },
    )
    deck_id = create_res.json()["id"]
    assert create_res.json()["cards"][0]["category"] == "Ramp"

    update_res = await client.put(
        f"{settings.API_V1_STR}/decks/{deck_id}",
        json={
            "cards": [
                {
                    "card_id": "sol-ring",
                    "quantity": 1,
                    "board": "main",
                    "category_override": "Win Condition",
                }
            ]
        },
    )
    assert update_res.status_code == 200, update_res.json()
    updated_card = update_res.json()["cards"][0]
    assert updated_card["category_override"] == "Win Condition"
    assert updated_card["category"] == "Win Condition"

    get_res = await client.get(f"{settings.API_V1_STR}/decks/{deck_id}")
    assert get_res.json()["cards"][0]["category"] == "Win Condition"
