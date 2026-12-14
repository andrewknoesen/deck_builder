# MTG Deck Builder - Architecture

> **Status: refreshed 2026-11-29**, current through Phase 19 (`PLAN.md`'s Status section; full
> phase detail in `MEMORY.md`). Originally written
> 2026-07-08; this replaces the earlier `ARCHITECTURE.md`/`AI_ARCHITECTURE.md`, which were
> pre-implementation planning docs describing features (a `DeckAdvisorAgent` chat widget with
> `search_cards`/`get_deck_stats` tools) that were never built as specified. See `docs/README.md`
> for the full docs index — this page is linked from there, not a replacement for it.

## Architecture Diagram

```mermaid
graph TB
    subgraph Client
        FE["Frontend<br/>React + Vite + TS"]
    end

    subgraph Backend["Backend — FastAPI (/api/v1)"]
        API["REST routers<br/>auth · users · cards · categories · decks · collection · ai · goldfish · tags"]
        Agents["Agent layer (Google ADK)<br/>rules_agent · deck_advisor_agent<br/>primer_agent · tag_describer_agent"]
        Tools["AI tools (plain functions)<br/>search_cards · search_cards_semantic<br/>search_owned_cards · search_owned_cards_semantic<br/>query_comprehensive_rules · lookup_glossary_term<br/>lookup_card_rulings"]
    end

    subgraph MCPProc["MCP server — separate process, stdio"]
        MCP["backend/app/mcp/server.py<br/>(FastMCP, bypasses ADK)"]
    end

    subgraph Data["Data stores"]
        DB[("Postgres / SQLite<br/>decks · cards · users · goldfish · tags")]
        Chroma[("ChromaDB<br/>RulesRAG · CardRAG · theme_seeds")]
    end

    Scryfall["Scryfall API"]
    Gemini["Gemini<br/>(via ADK)"]
    ExtClient["External MCP client<br/>Claude Desktop, etc."]

    FE -->|HTTP| API
    API --> DB
    API -->|card search / lookup| Scryfall
    API -->|"/ai/*, /tags/propose"| Agents
    Agents --> Gemini
    Agents --> Tools
    Tools --> DB
    Tools --> Chroma
    Tools --> Scryfall
    MCP -->|direct import, no ADK| Tools
    ExtClient -->|stdio| MCP
```

Renders on the hosted mkdocs site and directly on GitHub. Keep this in sync with section 1 below
when the shape of the system actually changes — don't let it drift the way the rest of this doc
already did once (see the status banner above).

## 1. Overview

- **Frontend**: React 19 + TypeScript + Vite, styled with Tailwind and MUI. Talks to the backend
  REST API and renders deck-building UI, stats, and an agent chat page.
- **Backend**: FastAPI service, the single source of truth for user/deck data. Proxies card data
  from Scryfall rather than storing full card details.
- **Database**: SQLModel (SQLAlchemy + Pydantic) ORM. Default `DATABASE_URL` is Postgres via
  `asyncpg`; async SQLite is used in tests. Migrations via Alembic (`backend/alembic/`).
- **Card data**: Scryfall API is the sole authority — see `backend/app/services/scryfall.py`
  (`ScryfallService`, async `httpx` client). Never hallucinate card data.
- **AI / Agent layer**: Google ADK. See `backend/app/ai/README.md` for the full breakdown. Four
  agents exist — `rules_agent`, an L3-judge agent with rules/glossary/ruling-lookup tools backed
  by a Chroma-indexed RAG over the MTG comprehensive rules; and `deck_advisor_agent`, which
  suggests additions/cuts for a specific deck using a stateless `search_cards` Scryfall tool plus
  deck stats/list folded into its prompt context, and searches the caller's own collection first
  (`search_owned_cards`, scoped through ADK's `tool_context`); `primer_agent`, which writes a prose
  deck primer; and `tag_describer_agent`, which describes a newly proposed tag. All are built with
  `make_agent` and run with `run_agent` (`backend/app/ai/agents/factory.py`). A third tool,
  `search_cards_semantic` (`backend/app/ai/tools/cards.py`), queries a separate `CardRAG`/
  `mtg_cards` Chroma collection (`backend/app/ai/rag/cards.py`) for synergy-style semantic search
  over card oracle text — used by `deck_advisor_agent` and by the frontend's per-card synergy
  lookup (Phase 6, frontend-only, no new backend endpoint).
- **Tags and categories**: each card gets exactly one of nine categories (heuristic in
  `services/categorize.py`, vector fallback for "Other", per-deck override) and any number of thematic
  tags matched by local embeddings. Only a new tag's description uses Gemini.
- **MCP server**: `backend/app/mcp/server.py` exposes five read-only AI tools (`search_cards`,
  `search_cards_semantic`, `query_comprehensive_rules`, `lookup_glossary_term`,
  `lookup_card_rulings`) to external MCP clients over stdio — a separate process, bypasses ADK and
  FastAPI entirely. See `docs/mcp_server.md` for the full design and setup.
- **Auth**: Google OAuth is the intended flow (ID token from the frontend, verified on the
  backend), but `backend/app/api/deps.py:get_current_user` is currently a **dev-mode stub** — it
  does not verify Google ID tokens yet; it returns/creates a placeholder dev user. Real ID token
  verification is a TODO, not implemented.

## 2. Directory Structure

See the root `CLAUDE.md` for the maintained directory tree — it's kept current there rather than
duplicated here.

## 3. API

Base URL: `/api/v1` (mounted in `backend/app/api/api.py`).

| Router | Prefix | Notes |
|---|---|---|
| `auth` | `/auth` | `POST /login` |
| `users` | `/users` | `POST /`, `GET /me` |
| `cards` | `/cards` | `GET /search`, `GET /{card_id}` — Scryfall proxy |
| `decks` | `/decks` | Full CRUD + `GET /{deck_id}/stats` + `POST /import` (paste-text import, best-effort — see `backend/app/services/deck_import.py`) |
| `collection` | `/collection` | Full CRUD for a user's card collection |
| `ai` | `/ai` | `POST /chat` (wired to `rules_agent`), `POST /suggest` (wired to `deck_advisor_agent`; takes `deck_id` + `query`, ownership-checked like every other deck route), `POST /primer` (wired to `primer_agent`, same ownership check) |
| `tags` | `/tags` | `GET /`, `GET /{name}/cards`, `POST /propose` (idempotent by name; a new tag costs one Gemini call) |
| `categories` | `/categories` | `GET /` — the nine categories, in display order |
| `goldfish` | `/goldfish` | `POST /sessions` (auto-creates a shuffled "Game start" root node; takes an optional `opponent_deck_id` for two-deck sessions, Phase 3d), `GET /sessions?deck_id=`, `GET /sessions/{id}` (flat node list, client builds the tree), `PATCH /sessions/{id}` (records a session outcome, Phase 7), `GET /analytics` (aggregate outcome stats across sessions, Phase 7), `POST /sessions/{id}/nodes` (free-text label/trackers, or a structured `action` — draw/play_land/cast/move_zone/set_life/shuffle/next_turn, each with a `self`/`opponent` `target` — applied server-side against the parent's `state`, including running `mana_spent`/`opponent_mana_spent` totals on `cast`, Phase 8), `DELETE /nodes/{id}` (cascades to descendants) — practice-mode branching action tree + assisted simulator, Phase 3a+3b+3d+7+8 |

For exact request/response shapes, read the router file directly (`backend/app/api/routes/`) and
its paired schema in `backend/app/schemas/` — they're the source of truth, not this doc.

## 4. What's not built yet

Kept here deliberately so this doc doesn't silently go stale again the way its predecessor did:

- **Format staples (Phase 15, parked)**: `StaplesPanel.tsx` renders hardcoded mock data; there is no
  backend. Phase 20 is blocked on it.
- **Real Google ID token verification**: see the Auth note above.
- **Practice Mode / goldfishing, 3c**: 3a (manual action log + branching tree), 3b (real
  library/hand/battlefield/graveyard/exile state, structured actions, mini-playmat UI), and 3d
  (a second, fully-manual opponent board) are all built — see the `goldfish` router above. 3c
  (rules-aware legality/resolution) is not — explicitly parked, no next-pick-up trigger, see
  `MEMORY.md`'s Phase 3 for the staged design.
- **Scryfall bulk-data ingestion — refresh script built, scheduling still open**:
  `backend/app/ai/ingestion/scryfall_ingestion.py`'s `run_ingestion()` pulls Scryfall's
  `default_cards` bulk file and upserts it into the local `Card` table (batched insert/update, not
  the one-row-at-a-time pattern `sync_cards` uses). `search_cards` (`backend/app/ai/tools/cards.py`)
  now checks that local cache first for plain name queries via a dedicated tool-side DB session
  (`backend/app/ai/tools/db.py` — ADK tools have no FastAPI-style DI, so this can't reuse
  `Depends(get_db)`), falling back to a live Scryfall call when the cache misses or the query uses
  Scryfall's `key:value` operator syntax (`t:`, `c:`, `f:`, ...), which the local cache doesn't
  replicate. **Still open**: the script is run by hand (`uv run python -m
  app.ai.ingestion.scryfall_ingestion`), not on any schedule — deferred until there's a real
  deployment target to schedule against (see Deferred in `PLAN.md`). Until it's run at least once,
  or if a card isn't in the bulk snapshot yet, `search_cards` transparently falls back to live
  Scryfall exactly as before.
- **MCP server over HTTP/SSE**: `backend/app/mcp/server.py` (Phase 9) only serves stdio today —
  a local-process-only transport. HTTP/SSE is explicitly gated on real auth landing first (see the
  Auth note above and `docs/mcp_server.md`), not a "later at our leisure" item.
