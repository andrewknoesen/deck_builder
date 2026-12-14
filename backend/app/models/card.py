from typing import Any

from sqlmodel import JSON, Column, Field, Index, SQLModel


class CardBase(SQLModel):
    id: str = Field(primary_key=True)
    name: str
    mana_cost: str | None = None
    type_line: str | None = None
    oracle_text: str | None = None
    colors: list[str] | None = Field(default=None, sa_column=Column(JSON))
    produced_mana: list[str] | None = Field(default=None, sa_column=Column(JSON))
    image_uris: dict[str, str] | None = Field(default=None, sa_column=Column(JSON))
    legalities: dict[str, str] | None = Field(default=None, sa_column=Column(JSON))
    # Scryfall's own price values are nullable per-key (e.g. `usd_foil` is
    # null for a non-foil-only print), unlike `legalities`' always-string
    # values -- hence `dict[str, str | None]` here, not `dict[str, str]`.
    prices: dict[str, str | None] | None = Field(default=None, sa_column=Column(JSON))
    # Raw Scryfall `card_faces` array, verbatim, for double-faced/split/adventure
    # cards -- each face has its own name/mana_cost/type_line/oracle_text/
    # image_uris. Only the front face's data is mirrored into the flat fields
    # above (see resolve_card_fields in app/services/scryfall.py); this is
    # what lets the UI show the back face too.
    card_faces: list[dict[str, Any]] | None = Field(
        default=None, sa_column=Column(JSON)
    )
    # Vector-classified category, populated offline by
    # app/ai/ingestion/category_fallback_backfill.py only for cards where
    # categorize_card's heuristic gives up with "Other" -- a property of the
    # card's own oracle text, reusable across every deck containing it, not
    # per-DeckCard. See DeckCard.category in app/models/deck.py for how it's
    # consumed.
    category_fallback: str | None = Field(default=None)


class Card(CardBase, table=True):
    # Mirrors migration 34f74e54c976. Declared here so `alembic --autogenerate`
    # doesn't see it as unknown and emit a drop. SQLite ignores the pg options.
    __table_args__ = (
        Index(
            "ix_card_name_trgm",
            "name",
            postgresql_using="gin",
            postgresql_ops={"name": "gin_trgm_ops"},
        ),
    )
