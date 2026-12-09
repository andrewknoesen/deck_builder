from datetime import datetime, timezone

from sqlmodel import Field, SQLModel


class Category(SQLModel, table=True):
    """One of the 9 fixed functional-category buckets categorize_card
    classifies into -- permanently closed set, not growable (see
    app/services/categorize.py's CATEGORY_SEED_DATA, the source of truth
    for these rows)."""

    name: str = Field(primary_key=True)
    description: str
    display_order: int


class Tag(SQLModel, table=True):
    """A thematic deckbuilding archetype/theme (Aristocrats, Voltron, ...),
    seeded in bulk via app/ai/ingestion/theme_seed_ingestion.py or proposed
    live via POST /tags/propose."""

    name: str = Field(primary_key=True)
    description: str
    # Naive UTC deliberately -- matches GoldfishSession/GoldfishNode's own
    # convention. A tz-aware default caused a real SQLite-vs-Postgres bug
    # there (asyncpg rejects mixing aware/naive datetimes against a
    # TIMESTAMP WITHOUT TIME ZONE column; see MEMORY.md Phase 3a).
    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc).replace(tzinfo=None)
    )


class CardTheme(SQLModel, table=True):
    """A card-to-tag match, keyed by card NAME (not Card.id, a per-printing
    Scryfall UUID) -- a tag is a property of what the card does, not which
    printing, mirroring card_embedding_ingestion.py's own choice to key the
    mtg_cards Chroma docs by card.name."""

    card_name: str = Field(primary_key=True)
    tag_name: str = Field(primary_key=True, foreign_key="tag.name")
    distance: float  # raw Chroma cosine distance, lower = closer match
