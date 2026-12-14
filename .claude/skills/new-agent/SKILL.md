---
name: new-agent
description: Add or change a Google ADK agent in deck_builder's backend/app/ai layer (prompt, tools, route, tests, docs). Use when a feature needs a new in-app LLM agent, a new agent tool, or a new /ai endpoint.
---

# New in-app agent

First question: does it need an LLM? Phase 19 replaced a planned LLM classifier with local embeddings
because Gemini calls cost money and block page views. LLM calls belong behind an explicit user action.

1. **Agent**: `backend/app/ai/agents/<name>/<name>_agent.py` plus an empty `__init__.py`. A `PROMPT`
   constant and a module-level `make_agent(...)`. No classes. `tools=[]` is fine (see `primer_agent`).
2. **Context**: precompute what the agent needs and put it in the prompt (`_build_primer_context` in
   `backend/app/api/routes/ai.py`). Cap anything that grows with user data. For a large pool such as
   the collection, give it a search tool instead of dumping the data in.
3. **Tools**: plain async functions in `backend/app/ai/tools/`; the docstring is what the model sees.
   - DB access only through `get_tool_session()`, never `Depends` or `app.core.db.engine`.
   - Per-user data: keyword-only `tool_context: ToolContext`, then `int(tool_context.session.user_id)`.
     See `tools/collection.py`. Never take a user id as a model-supplied argument.
   - Card facts come from Scryfall or the local `Card` table, never model memory.
   - Scryfall legality keys are lowercase; deck formats are stored capitalised. Lowercase before lookup.
4. **Invoke**: `await run_agent(agent, prompt, user_id=str(current_user.id))` from `agents/factory.py`.
   Don't hand-roll an `InMemoryRunner` loop.
5. **Route**: in `api/routes/ai.py`, with request/response schemas in `schemas/ai.py`. Deck routes
   check ownership (404, then 403).
6. **Tests**: patch `InMemoryRunner.run_async` as `test_ai.py` does, and assert on the captured prompt
   text. Cover 404, 403, and the tool list. Never call a real model in tests.
7. **Docs**: `backend/app/ai/README.md`, the CLAUDE.md agent table, and the API table in
   `docs/ARCHITECTURE.md`.

Run the `check` skill. Live verification spends Gemini tokens: state how many calls, and ask first.
