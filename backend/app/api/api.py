from fastapi import APIRouter

from app.api.routes import (
    ai,
    auth,
    cards,
    categories,
    collection,
    decks,
    goldfish,
    tags,
    users,
)

api_router = APIRouter()

api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
api_router.include_router(users.router, prefix="/users", tags=["users"])
api_router.include_router(cards.router, prefix="/cards", tags=["cards"])
api_router.include_router(decks.router, prefix="/decks", tags=["decks"])
api_router.include_router(collection.router, prefix="/collection", tags=["collection"])
api_router.include_router(ai.router, prefix="/ai", tags=["ai"])
api_router.include_router(goldfish.router, prefix="/goldfish", tags=["goldfish"])
api_router.include_router(tags.router, prefix="/tags", tags=["tags"])
api_router.include_router(categories.router, prefix="/categories", tags=["categories"])
