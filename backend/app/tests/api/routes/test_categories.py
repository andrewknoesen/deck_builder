import pytest
from httpx import AsyncClient

from app.core.config import settings
from app.models.labels import Category
from app.services.categorize import CATEGORY_SEED_DATA


@pytest.mark.asyncio
async def test_list_categories_returns_seeded_rows_in_display_order(
    client: AsyncClient, db_session
) -> None:
    db_session.add_all(
        [
            Category(name=name, description=description, display_order=order)
            for name, description, order in CATEGORY_SEED_DATA
        ]
    )
    await db_session.commit()

    response = await client.get(f"{settings.API_V1_STR}/categories/")

    assert response.status_code == 200
    body = response.json()
    assert len(body) == 9
    assert [c["name"] for c in body] == [name for name, _, _ in CATEGORY_SEED_DATA]
    assert [c["display_order"] for c in body] == list(range(9))
