from sqlalchemy import delete
from sqlalchemy.ext.asyncio import AsyncSession

from app.ai.types import PipelineContext, ProcessedChunk
from app.ai.vector_store.chroma import ChromaVectorStore
from app.ai.vector_store.embedding import shared_embedder
from app.core.logging import logger
from app.models.labels import CardTheme, Tag

_CONTEXT = PipelineContext(execution_id="theme_classification", timestamp=0)


def _mtg_cards_store() -> ChromaVectorStore:
    """A fresh connection per call, matching this codebase's tool convention
    (own client per call, no shared long-lived handle) -- see tools/README's
    'self-contained, no FastAPI request-cycle dependency' note. Also makes
    this directly patchable in tests without needing import-time mocking."""
    return ChromaVectorStore(
        collection_name="mtg_cards", embedding_model=shared_embedder
    )


def _theme_seeds_store() -> ChromaVectorStore:
    return ChromaVectorStore(
        collection_name="theme_seeds", embedding_model=shared_embedder
    )


def upsert_tag_seed(tag: Tag) -> None:
    """Embeds and upserts this tag's description into the 'theme_seeds'
    Chroma collection -- the tag descriptions' own index, distinct from
    'mtg_cards' (which classify_tag queries against to find matching cards).
    """
    chunk = ProcessedChunk(
        id=tag.name, text=f"{tag.name}: {tag.description}", metadata={"name": tag.name}
    )
    shared_embedder.embed([chunk], _CONTEXT)
    _theme_seeds_store().upsert([chunk], _CONTEXT)


async def classify_tag(tag: Tag, session: AsyncSession, k: int = 40) -> int:
    """
    Query mtg_cards (the existing card-embedding collection) for the k
    nearest cards to this tag's description, replace this tag's CardTheme
    rows with the new matches. Used both by the initial batch seed and the
    live propose-tag route -- exactly one classification implementation,
    not two.
    """
    query_text = f"{tag.name}: {tag.description}"
    matches = _mtg_cards_store().search(query_text, limit=k)

    await session.execute(delete(CardTheme).where(CardTheme.tag_name == tag.name))
    session.add_all(
        CardTheme(
            card_name=match.id,
            tag_name=tag.name,
            distance=match.distance if match.distance is not None else 0.0,
        )
        for match in matches
    )
    await session.commit()

    logger.info(f"Classified tag {tag.name!r}: {len(matches)} matched cards")
    return len(matches)
