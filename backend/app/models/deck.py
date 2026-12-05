from typing import Any

from sqlmodel import Field, Relationship, SQLModel

from app.models.card import Card
from app.services.categorize import categorize_card


class DeckCardBase(SQLModel):
    card_id: str = Field(primary_key=True)  # Scryfall ID
    quantity: int = 1
    board: str = Field(default="main", primary_key=True)  # main, side, maybe, commander
    # Manual override for the computed `category` (see app/services/categorize.py).
    # None means "use the heuristic"; any taxonomy string here wins over it.
    category_override: str | None = Field(default=None)


class DeckCard(DeckCardBase, table=True):
    deck_id: int | None = Field(default=None, foreign_key="deck.id", primary_key=True)
    card_id: str = Field(foreign_key="card.id", primary_key=True)

    deck: "Deck" = Relationship(back_populates="cards")
    card: "Card" = Relationship()

    @property
    def category(self) -> str:
        """Resolved functional category: manual override wins; else the
        heuristic; else, only when the heuristic gives up with "Other", the
        vector-classified fallback precomputed offline onto Card.category_fallback
        (see app/ai/ingestion/category_fallback_backfill.py). This property
        stays synchronous on purpose -- it only ever reads that already-computed
        column, it never runs the embedding step itself."""
        if self.category_override:
            return self.category_override
        if not self.card:
            return "Other"
        result = categorize_card(self.card)
        if result == "Other" and self.card.category_fallback:
            return self.card.category_fallback
        return result


class DeckCardCreate(DeckCardBase):
    pass


# --- Deck ---


class DeckBase(SQLModel):
    title: str
    format: str | None = None
    user_id: int = Field(foreign_key="user.id")


class Deck(DeckBase, table=True):
    id: int | None = Field(default=None, primary_key=True)

    # Relationships
    cards: list[DeckCard] = Relationship(
        back_populates="deck", sa_relationship_kwargs={"cascade": "all, delete-orphan"}
    )


class DeckCreate(DeckBase):
    user_id: int | None = None  # derived server-side from the authenticated user
    cards: list[DeckCardCreate] | None = None


class DeckUpdate(SQLModel):
    title: str | None = None
    format: str | None = None
    cards: list[DeckCardCreate] | None = None


class ScryfallCardPublic(SQLModel):
    id: str
    name: str
    mana_cost: str | None = None
    type_line: str | None = None
    oracle_text: str | None = None
    colors: list[str] | None = None
    produced_mana: list[str] | None = None
    image_uris: dict[str, str] | None = None
    legalities: dict[str, str] | None = None
    prices: dict[str, str | None] | None = None
    card_faces: list[dict[str, Any]] | None = None


class DeckCardPublic(DeckCardBase):
    card: ScryfallCardPublic | None = None
    category: str = "Other"
    # Populated at the route level (app/api/routes/decks.py) via one batched
    # CardTheme query per request -- unlike `category` this needs a DB read,
    # so it can't be a sync property on DeckCard the way category is. See
    # CardTheme's docstring: keyed by card name, not Card.id.
    tags: list[str] = []


class DeckPublic(DeckBase):
    id: int
    cards: list[DeckCardPublic] = []
