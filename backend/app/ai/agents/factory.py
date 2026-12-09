from collections.abc import Callable

from google.adk.agents import Agent
from google.adk.runners import InMemoryRunner
from google.genai import types as genai_types

from app.core.config import settings


def make_agent(
    *, name: str, description: str, instruction: str, tools: list[Callable]
) -> Agent:
    """
    Thin factory for this codebase's ADK Agent instances: Gemini model from
    settings plus plain-function tools, nothing else. Extracted once a
    second agent (deck_advisor_agent) duplicated rules_agent's boilerplate —
    see MEMORY.md's Phase 1 for why this waited until then.
    """
    return Agent(
        name=name,
        model=settings.AI_MODEL_NAME,
        description=description,
        instruction=instruction,
        tools=tools,
    )


async def run_agent(agent: Agent, prompt: str, *, user_id: str) -> str:
    """
    Run one stateless turn and return the agent's final text ("" if it produced
    none). `user_id` reaches tools as `tool_context.session.user_id`, so pass the
    real user's id for any agent with user-scoped tools.
    """
    runner = InMemoryRunner(agent=agent)
    session = await runner.session_service.create_session(
        app_name=runner.app_name, user_id=user_id
    )
    message = genai_types.Content(role="user", parts=[genai_types.Part(text=prompt)])

    final_text = ""
    async for event in runner.run_async(
        user_id=session.user_id, session_id=session.id, new_message=message
    ):
        if event.is_final_response() and event.content and event.content.parts:
            final_text = event.content.parts[0].text or ""

    return final_text
