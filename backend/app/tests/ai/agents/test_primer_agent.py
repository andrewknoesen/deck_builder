from app.ai.agents.primer.primer_agent import PROMPT, primer_agent
from app.core.config import settings


def test_primer_agent_has_no_tools() -> None:
    # A primer describes cards already known to be in the deck -- no need to
    # discover new candidates via search, unlike deck_advisor_agent.
    assert primer_agent.tools == []


def test_primer_agent_uses_configured_model() -> None:
    assert primer_agent.model == settings.AI_MODEL_NAME


def test_prompt_instructs_prose_not_fixed_sections() -> None:
    assert "**Suggestions**" not in PROMPT
    assert "prose" in PROMPT.lower()


def test_prompt_instructs_grounding_in_given_data() -> None:
    assert "never invent" in PROMPT.lower()
