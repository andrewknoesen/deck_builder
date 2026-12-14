"""
Category-fallback classification: embeds each of the 9 fixed Category
descriptions once via the shared sentence-transformer embedder, then
cosine-compares a card's oracle text against them to pick the closest
category.

Deliberately kept OUT of app/services/categorize.py: categorize.py is
imported at module import time by app.models.deck (DeckCard.category), which
in turn is imported practically everywhere (routes, tests). Pulling the AI
stack's shared_embedder into that import chain would eagerly load the
~440MB sentence-transformer model on every process start. This module is
only ever imported by the offline backfill script
(app/ai/ingestion/category_fallback_backfill.py) -- DeckCard.category itself
stays synchronous and only reads the already-computed Card.category_fallback
column, never this module.

No Chroma collection here on purpose: there are only ever 9 fixed
categories, so 9 (name, vector) pairs computed once and held in memory beats
a vector-DB round trip for every classification.
"""

import numpy as np
from sentence_transformers.util import cos_sim

from app.ai.types import PipelineContext, ProcessedChunk
from app.ai.vector_store.embedding import shared_embedder
from app.models.card import Card
from app.models.labels import Category

_CONTEXT = PipelineContext(execution_id="category_fallback", timestamp=0)


def get_category_vectors(categories: list[Category]) -> dict[str, np.ndarray]:
    """Embeds each category's description. Caller-supplied `categories` (not
    a module-level cache keyed off nothing) so tests can pass fixtures
    without a DB, but the result IS itself an in-process cache the caller is
    expected to compute once and reuse across every card in a backfill run."""
    chunks = [ProcessedChunk(id=c.name, text=c.description) for c in categories]
    shared_embedder.embed(chunks, _CONTEXT)
    return {chunk.id: np.array(chunk.embedding) for chunk in chunks}


def classify_category_fallback(
    card: Card, category_vectors: dict[str, np.ndarray]
) -> str:
    """Embeds the card's oracle text and cosine-compares against the 9
    in-memory category vectors, returning the name of the closest one."""
    text = "\n".join([card.name, card.type_line or "", card.oracle_text or ""])
    chunk = ProcessedChunk(id=card.name, text=text)
    shared_embedder.embed([chunk], _CONTEXT)
    card_vector = np.array(chunk.embedding)

    return max(
        category_vectors,
        key=lambda name: float(cos_sim(card_vector, category_vectors[name])),
    )
