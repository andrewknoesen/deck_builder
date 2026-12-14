from unittest.mock import patch

import pytest
from sqlmodel import select

import app.ai.ingestion.category_fallback_backfill as backfill_module
from app.ai.ingestion.category_fallback_backfill import run_backfill
from app.models.card import Card


class _SessionCtx:
    """Matches get_tool_session()'s real async-context-manager return shape."""

    def __init__(self, session):
        self._session = session

    async def __aenter__(self):
        return self._session

    async def __aexit__(self, *exc):
        return False


@pytest.mark.asyncio
async def test_backfill_classifies_once_per_name_and_fans_out_to_every_printing(
    db_session,
) -> None:
    # Three "Other"-category printings of the same name (a vanilla
    # instant with no matching heuristic phrase) plus one unrelated Land
    # (never "Other", should be skipped entirely).
    db_session.add_all(
        [
            Card(
                id="mystery-1",
                name="Mystery Spell",
                type_line="Instant",
                oracle_text="Do a mysterious thing.",
            ),
            Card(
                id="mystery-2",
                name="Mystery Spell",
                type_line="Instant",
                oracle_text="Do a mysterious thing.",
            ),
            Card(
                id="mystery-3",
                name="Mystery Spell",
                type_line="Instant",
                oracle_text="Do a mysterious thing.",
            ),
            Card(id="forest-1", name="Forest", type_line="Basic Land - Forest"),
        ]
    )
    await db_session.commit()

    classify_calls = []

    def fake_classify(card, category_vectors):
        classify_calls.append(card.name)
        return "Removal"

    with (
        patch.object(
            backfill_module, "get_tool_session", lambda: _SessionCtx(db_session)
        ),
        patch.object(backfill_module, "get_category_vectors", return_value={}),
        patch.object(
            backfill_module, "classify_category_fallback", side_effect=fake_classify
        ),
    ):
        updated_names = await run_backfill()

    # Only one unique name needed classifying -- classified exactly once,
    # not once per printing.
    assert updated_names == 1
    assert classify_calls == ["Mystery Spell"]

    result = await db_session.execute(select(Card).where(Card.name == "Mystery Spell"))
    printings = list(result.scalars().all())
    assert len(printings) == 3
    assert all(c.category_fallback == "Removal" for c in printings)

    forest = await db_session.get(Card, "forest-1")
    assert forest.category_fallback is None
