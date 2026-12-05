from app.ai.agents.factory import make_agent, run_agent
from app.models.labels import Tag

PROMPT = """You are a Magic: The Gathering deckbuilding archetype describer.
Your goal is to describe a proposed deckbuilding archetype/theme (e.g. "Aristocrats",
"Voltron", "Storm") in 1-2 sentences, in the same style as the existing tag examples
you're given.

This text describes a general strategy pattern, not any specific card -- never assert
that a particular card exists or what it does; that's a different tool's job, not yours.

Write ONLY the 1-2 sentence description itself, no preamble, no restating the tag name."""

tag_describer_agent = make_agent(
    name="tag_describer_agent",
    description=(
        "Describes a proposed MTG deckbuilding archetype/theme in 1-2 sentences, "
        "grounded by a few-shot sample of existing tag descriptions for stylistic "
        "consistency."
    ),
    instruction=PROMPT,
    tools=[],
)


def _build_describe_context(name: str, existing_tags: list[Tag]) -> str:
    examples = (
        "\n".join(f"- {t.name}: {t.description}" for t in existing_tags)
        or "(no existing tags yet)"
    )
    return f"""Existing tags, for style reference:
{examples}

Describe the following proposed archetype/theme: {name}"""


async def describe_tag(name: str, existing_tags: list[Tag]) -> str:
    """
    Invokes tag_describer_agent to generate a 1-2 sentence description for a
    proposed tag name, grounded by a few-shot sample of existing Tag rows
    (precompute-and-pass, not a DB-aware tool, matching this codebase's
    convention for every other context-building step -- see app/api/routes/ai.py).
    Used by both the initial batch seed (theme_seed_ingestion.py) and the live
    POST /tags/propose route -- one implementation, not two.
    """
    text = await run_agent(
        tag_describer_agent,
        _build_describe_context(name, existing_tags),
        user_id="tag_describer",
    )
    return text.strip()
