from typing import Any

from pydantic import BaseModel


class TagPublic(BaseModel):
    name: str
    description: str


class TagProposeRequest(BaseModel):
    name: str


class TagProposeResponse(BaseModel):
    name: str
    description: str
    matched_card_count: int


class TagCardPublic(BaseModel):
    """A card matched to a tag, shaped like app/models/deck.py's
    ScryfallCardPublic plus the match's Chroma distance."""

    id: str
    name: str
    mana_cost: str | None = None
    type_line: str | None = None
    oracle_text: str | None = None
    colors: list[str] | None = None
    image_uris: dict[str, str] | None = None
    legalities: dict[str, str] | None = None
    card_faces: list[dict[str, Any]] | None = None
    distance: float
