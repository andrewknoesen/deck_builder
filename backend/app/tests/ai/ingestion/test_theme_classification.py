from unittest.mock import MagicMock, patch

import pytest
from sqlmodel import select

from app.ai.ingestion import theme_classification
from app.ai.ingestion.theme_classification import classify_tag
from app.ai.types import ProcessedChunk
from app.models.labels import CardTheme, Tag


@pytest.mark.asyncio
async def test_classify_tag_replaces_not_appends(db_session) -> None:
    tag = Tag(name="Aristocrats", description="Sacrifice creatures for value.")
    db_session.add(tag)
    # A stale match from a previous, since-edited classification run.
    db_session.add(
        CardTheme(card_name="Old Card", tag_name="Aristocrats", distance=0.5)
    )
    await db_session.commit()

    fake_store = MagicMock()
    fake_store.search.return_value = [
        ProcessedChunk(id="Blood Artist", text="...", distance=0.1),
        ProcessedChunk(id="Zulaport Cutthroat", text="...", distance=0.2),
    ]

    with patch.object(
        theme_classification, "_mtg_cards_store", return_value=fake_store
    ):
        count = await classify_tag(tag, db_session)

    assert count == 2

    result = await db_session.execute(
        select(CardTheme).where(CardTheme.tag_name == "Aristocrats")
    )
    rows = result.scalars().all()
    names = sorted(r.card_name for r in rows)
    assert names == ["Blood Artist", "Zulaport Cutthroat"]
    assert "Old Card" not in names


@pytest.mark.asyncio
async def test_classify_tag_defaults_missing_distance_to_zero(db_session) -> None:
    tag = Tag(name="Storm", description="Cast many cheap spells in one turn.")
    db_session.add(tag)
    await db_session.commit()

    fake_store = MagicMock()
    fake_store.search.return_value = [ProcessedChunk(id="Grapeshot", text="...")]

    with patch.object(
        theme_classification, "_mtg_cards_store", return_value=fake_store
    ):
        await classify_tag(tag, db_session)

    result = await db_session.execute(
        select(CardTheme).where(CardTheme.card_name == "Grapeshot")
    )
    row = result.scalar_one()
    assert row.distance == 0.0


def test_upsert_tag_seed_embeds_and_upserts_into_theme_seeds() -> None:
    tag = Tag(name="Voltron", description="Stack auras/equipment onto one creature.")
    fake_store = MagicMock()

    with (
        patch.object(
            theme_classification, "_theme_seeds_store", return_value=fake_store
        ),
        patch.object(theme_classification.shared_embedder, "embed") as mock_embed,
    ):
        theme_classification.upsert_tag_seed(tag)

    mock_embed.assert_called_once()
    fake_store.upsert.assert_called_once()
    chunks = fake_store.upsert.call_args.args[0]
    assert chunks[0].id == "Voltron"
    assert chunks[0].text == "Voltron: Stack auras/equipment onto one creature."
