from unittest.mock import AsyncMock

import httpx
import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.main import app
from app.models.card import Card
from app.services.scryfall import get_scryfall_service


@pytest.mark.asyncio
async def test_local_search_finds_substring_match(
    client: AsyncClient, db_session: AsyncSession
) -> None:
    db_session.add_all(
        [
            Card(id="ct-1", name="Command Tower", type_line="Land"),
            Card(id="lb-1", name="Lightning Bolt", type_line="Instant"),
        ]
    )
    await db_session.commit()

    response = await client.get(f"{settings.API_V1_STR}/cards/local-search?q=tower")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["name"] == "Command Tower"


@pytest.mark.asyncio
async def test_local_search_dedupes_reprints_by_name(
    client: AsyncClient, db_session: AsyncSession
) -> None:
    db_session.add_all(
        [
            Card(id="ct-1", name="Command Tower", type_line="Land"),
            Card(id="ct-2", name="Command Tower", type_line="Land"),
            Card(id="ct-3", name="Command Tower", type_line="Land"),
        ]
    )
    await db_session.commit()

    response = await client.get(f"{settings.API_V1_STR}/cards/local-search?q=command")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1


@pytest.mark.asyncio
async def test_local_search_empty_query_returns_empty(client: AsyncClient) -> None:
    response = await client.get(f"{settings.API_V1_STR}/cards/local-search?q=")
    assert response.status_code == 200
    assert response.json() == []


@pytest.mark.asyncio
async def test_local_search_falls_back_to_scryfall_on_cache_miss(
    client: AsyncClient,
) -> None:
    """An empty/stale local Card table (e.g. before ingestion has ever run)
    must not surface as "no results" -- it should fall back to live
    Scryfall."""
    mock = AsyncMock()
    mock.search_cards.return_value = {
        "data": [
            {
                "id": "sol-ring-id",
                "name": "Sol Ring",
                "mana_cost": "{1}",
                "type_line": "Artifact",
                "oracle_text": "{T}: Add {C}{C}.",
                "colors": [],
                "produced_mana": ["C"],
                "legalities": {"commander": "legal"},
                "image_uris": {"normal": "http://img"},
            }
        ]
    }
    app.dependency_overrides[get_scryfall_service] = lambda: mock

    response = await client.get(f"{settings.API_V1_STR}/cards/local-search?q=Sol+Ring")

    del app.dependency_overrides[get_scryfall_service]

    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["name"] == "Sol Ring"
    assert data[0]["id"] == "sol-ring-id"
    mock.search_cards.assert_awaited_once_with("Sol Ring")


@pytest.mark.asyncio
async def test_local_search_returns_empty_when_scryfall_fallback_also_misses(
    client: AsyncClient,
) -> None:
    mock = AsyncMock()
    mock.search_cards.side_effect = httpx.HTTPStatusError(
        "Not Found",
        request=httpx.Request("GET", "http://test"),
        response=httpx.Response(404, request=httpx.Request("GET", "http://test")),
    )
    app.dependency_overrides[get_scryfall_service] = lambda: mock

    response = await client.get(
        f"{settings.API_V1_STR}/cards/local-search?q=asdfghjklnonsense"
    )

    del app.dependency_overrides[get_scryfall_service]

    assert response.status_code == 200
    assert response.json() == []


@pytest.mark.asyncio
async def test_search_cards(client: AsyncClient) -> None:
    # Use a query that is very likely to return Black Lotus
    response = await client.get(
        f'{settings.API_V1_STR}/cards/search?q=name:"Black Lotus"'
    )
    assert response.status_code == 200
    content = response.json()
    assert "data" in content
    assert len(content["data"]) > 0
    # Any version of Black Lotus should have the correct name
    assert any("Black Lotus" in card["name"] for card in content["data"])


@pytest.mark.asyncio
async def test_get_card_by_id(client: AsyncClient) -> None:
    # Use a known Scryfall ID for Black Lotus (Alpha)
    card_id = "bd8fa327-dd41-4737-8f19-2cf5eb1f7cdd"
    response = await client.get(f"{settings.API_V1_STR}/cards/{card_id}")
    assert response.status_code == 200, response.json()
    data = response.json()
    assert data["name"] == "Black Lotus"
    assert data["id"] == card_id
