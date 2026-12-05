from types import SimpleNamespace
from unittest.mock import patch

import pytest
from google.adk.runners import InMemoryRunner

from app.ai.agents.tag_describer.tag_describer_agent import (
    PROMPT,
    describe_tag,
    tag_describer_agent,
)
from app.core.config import settings
from app.models.labels import Tag


def test_tag_describer_agent_has_no_tools() -> None:
    # Describes a strategy pattern from a name + few-shot examples -- no
    # need to discover cards/data, unlike deck_advisor_agent.
    assert tag_describer_agent.tools == []


def test_tag_describer_agent_uses_configured_model() -> None:
    assert tag_describer_agent.model == settings.AI_MODEL_NAME


def test_prompt_instructs_short_description() -> None:
    assert "1-2 sentence" in PROMPT


def test_prompt_notes_no_card_grounding_needed() -> None:
    # This agent describes a strategy pattern, never asserts a specific card
    # exists -- unlike rules_agent/deck_advisor_agent it doesn't need the
    # "never invent a card name" discipline.
    assert "never assert" in PROMPT.lower()


@pytest.mark.asyncio
async def test_describe_tag_invokes_agent_and_returns_stripped_text() -> None:
    captured_message = {}

    async def fake_run_async(self, *, user_id, session_id, new_message, **kwargs):
        captured_message["text"] = new_message.parts[0].text
        event = SimpleNamespace(
            content=SimpleNamespace(
                parts=[SimpleNamespace(text="  Sacrifice creatures for value.  ")]
            ),
            is_final_response=lambda: True,
        )
        yield event

    existing = [Tag(name="Tokens", description="Make and go wide with tokens.")]

    with patch.object(InMemoryRunner, "run_async", fake_run_async):
        result = await describe_tag("Aristocrats", existing)

    assert result == "Sacrifice creatures for value."
    assert "Tokens" in captured_message["text"]
    assert "Aristocrats" in captured_message["text"]
