"""Shared test-data builders. Add one here once a second test file needs it."""

from unittest.mock import AsyncMock

from app.core.config import settings
from app.main import app
from app.models.user import User
from app.services.scryfall import get_scryfall_service
from httpx import AsyncClient


async def make_user(db_session, email: str, sub: str) -> User:
    user = User(email=email, google_sub=sub, full_name="Test User")
    db_session.add(user)
    await db_session.commit()
    await db_session.refresh(user)
    return user


async def make_deck(
    client: AsyncClient,
    user: User,
    title: str,
    cards: list[dict] | None = None,
    deck_format: str | None = None,
) -> int:
    """
    Create a deck through the API (Scryfall mocked) and return its id. The route
    assigns it to whatever `get_current_user` resolves to, so override that
    dependency first when the deck must belong to someone else.
    """
    app.dependency_overrides[get_scryfall_service] = lambda: AsyncMock()
    try:
        res = await client.post(
            f"{settings.API_V1_STR}/decks/",
            json={
                "title": title,
                "format": deck_format,
                "user_id": user.id,
                "cards": cards or [],
            },
        )
    finally:
        del app.dependency_overrides[get_scryfall_service]
    assert res.status_code == 200
    return res.json()["id"]
