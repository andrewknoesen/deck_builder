from unittest.mock import AsyncMock, patch

import pytest
from httpx import AsyncClient

from app.api.routes import tags as tags_module
from app.core.config import settings
from app.models.card import Card
from app.models.labels import CardTheme, Tag


@pytest.mark.asyncio
async def test_list_tags_returns_all(client: AsyncClient, db_session) -> None:
    db_session.add_all(
        [
            Tag(name="Aristocrats", description="Sacrifice creatures for value."),
            Tag(name="Voltron", description="Stack auras/equipment on one creature."),
        ]
    )
    await db_session.commit()

    response = await client.get(f"{settings.API_V1_STR}/tags/")

    assert response.status_code == 200
    names = {t["name"] for t in response.json()}
    assert names == {"Aristocrats", "Voltron"}


@pytest.mark.asyncio
async def test_get_tag_cards_orders_by_distance(
    client: AsyncClient, db_session
) -> None:
    db_session.add(
        Tag(name="Aristocrats", description="Sacrifice creatures for value.")
    )
    db_session.add_all(
        [
            Card(id="blood-artist", name="Blood Artist", type_line="Creature"),
            Card(id="zulaport", name="Zulaport Cutthroat", type_line="Creature"),
        ]
    )
    db_session.add_all(
        [
            CardTheme(card_name="Blood Artist", tag_name="Aristocrats", distance=0.3),
            CardTheme(
                card_name="Zulaport Cutthroat", tag_name="Aristocrats", distance=0.1
            ),
        ]
    )
    await db_session.commit()

    response = await client.get(f"{settings.API_V1_STR}/tags/Aristocrats/cards")

    assert response.status_code == 200
    body = response.json()
    assert [c["name"] for c in body] == ["Zulaport Cutthroat", "Blood Artist"]
    assert body[0]["distance"] == 0.1


@pytest.mark.asyncio
async def test_propose_tag_idempotent_for_existing_name(
    client: AsyncClient, db_session
) -> None:
    db_session.add(
        Tag(name="Aristocrats", description="Sacrifice creatures for value.")
    )
    await db_session.commit()

    with (
        patch.object(tags_module, "describe_tag", AsyncMock()) as mock_describe,
        patch.object(tags_module, "classify_tag", AsyncMock()) as mock_classify,
        patch.object(tags_module, "upsert_tag_seed") as mock_upsert,
    ):
        response = await client.post(
            f"{settings.API_V1_STR}/tags/propose", json={"name": "aristocrats"}
        )

    assert response.status_code == 200
    body = response.json()
    assert body["name"] == "Aristocrats"
    assert body["description"] == "Sacrifice creatures for value."
    assert body["matched_card_count"] == 0

    mock_describe.assert_not_called()
    mock_classify.assert_not_called()
    mock_upsert.assert_not_called()


@pytest.mark.asyncio
async def test_propose_tag_creates_new_tag(client: AsyncClient, db_session) -> None:
    with (
        patch.object(
            tags_module, "describe_tag", AsyncMock(return_value="A new archetype.")
        ) as mock_describe,
        patch.object(
            tags_module, "classify_tag", AsyncMock(return_value=7)
        ) as mock_classify,
        patch.object(tags_module, "upsert_tag_seed") as mock_upsert,
    ):
        response = await client.post(
            f"{settings.API_V1_STR}/tags/propose", json={"name": "Superfriends"}
        )

    assert response.status_code == 200
    body = response.json()
    assert body == {
        "name": "Superfriends",
        "description": "A new archetype.",
        "matched_card_count": 7,
    }
    mock_describe.assert_called_once()
    mock_classify.assert_called_once()
    mock_upsert.assert_called_once()
