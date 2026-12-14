# deck_builder

AI-powered Magic: The Gathering deck building assistant. FastAPI backend + React/TypeScript frontend with a Google ADK agent layer for rules lookups, card analysis, and deck suggestions. Target: a public SaaS for serious MTG players.

**Repo:** https://github.com/andrewknoesen/deck_builder (trunk: `main`)

**Where things stand:** `PLAN.md` (status table, next up, deferred). Full docs index: `docs/README.md`.

---

## Architecture

```
deck_builder/
├── backend/                    ← FastAPI app (uv, Python 3.13)
│   ├── alembic/                ← migrations
│   └── app/
│       ├── ai/                 ← agent layer; see its README.md
│       │   ├── agents/         ← one subfolder per ADK agent, plus factory.py
│       │   ├── tools/          ← plain functions the agents call
│       │   ├── rag/            ← RulesRAG, CardRAG (Chroma)
│       │   ├── ingestion/      ← hand-run batch jobs (rules, cards, embeddings, themes)
│       │   └── vector_store/   ← Chroma client, shared embedding model
│       ├── api/routes/         ← ai, auth, cards, categories, collection, decks, goldfish, tags, users
│       ├── core/               ← config (pydantic-settings), db, logging
│       ├── mcp/                ← stdio MCP server exposing the AI tools
│       ├── models/             ← SQLModel ORM models
│       ├── schemas/            ← Pydantic request/response schemas
│       ├── services/           ← Scryfall client, stats, categorize, goldfish, deck import
│       └── tests/              ← conftest.py fixtures, factories.py builders
├── frontend/src/               ← React 19, TypeScript, Vite, Tailwind, MUI
│   ├── pages/  components/  context/  hooks/  utils/  types/
│   └── api/client.ts           ← the only API client
├── bin/check.sh                ← the quality gate; CI runs the same script
├── .claude/                    ← agents, skills, hooks
└── docker-compose.yml          ← local dev stack
```

---

## Tech Stack

| Layer | Tech |
|---|---|
| Backend | FastAPI, SQLModel, Alembic, uv |
| Frontend | React 19, TypeScript, Vite, Tailwind, MUI, react-query |
| Database | PostgreSQL (asyncpg) in dev; in-memory SQLite in tests |
| AI | Google ADK, Gemini 2.5 Flash, Chroma, sentence-transformers (local) |
| Card Data | Scryfall API |
| Infra | Docker Compose, GitHub Actions |

---

## Agent Layer

| Agent | Purpose | Tools | Called from |
|---|---|---|---|
| `rules_agent` | L3 judge | rules, glossary, rulings lookup | `POST /ai/chat` |
| `deck_advisor_agent` | Adds/cuts, owned cards first | card search, owned-card search (name and semantic) | `POST /ai/suggest` |
| `primer_agent` | Prose deck write-up | none | `POST /ai/primer` |
| `tag_describer_agent` | Describes a proposed tag | none | `POST /tags/propose`, theme seeding |

Both factories live in `backend/app/ai/agents/factory.py`: `make_agent` builds an agent, `run_agent` runs
one turn. Config is in `backend/app/core/config.py` (`GOOGLE_API_KEY`, `CHROMA_HOST`, `AI_MODEL_NAME`).

---

## Working on this repo

```bash
bin/check.sh              # everything CI checks; also: bin/check.sh backend | frontend
docker compose up         # full stack: frontend :5173, backend :8080, postgres :5433, chroma :8001
cd backend && uv sync     # standalone uv project; never run uv from the repo root
cd frontend && npm ci
```

`.python-version`, `backend/.python-version` and `backend/Dockerfile` stay on the same Python version.

- **Done means `bin/check.sh` passes** and the result was reported honestly. UI changes are also checked
  in the browser.
- **Gemini calls cost money.** Say how many live calls a task needs before making them. Prefer local
  embeddings to an LLM for classification.
- **Clean up**: no background polls, throwaway containers or test rows left behind. A subagent finishes
  with a real report, never "waiting for a background task".
- **Read `MEMORY.md` by section** (`grep -n '^## Phase\|^### Phase' MEMORY.md`). It is ~3,000 lines.
- **Finished work gets recorded** with the `ship-phase` skill.

---

## Key Conventions

- **Card data = Scryfall only.** Never hallucinate card names, costs, or rules text. Use `ScryfallService` or the Scryfall tools.
- **Agent tools are plain async functions** registered directly on the ADK `Agent` — not classes. See `tools/rules.py` for the pattern.
- **New agents** come from `make_agent`, live in their own subfolder under `agents/`, and run through `run_agent`. Share code with factory *functions*, not a class hierarchy.
- **Backend REST endpoints** live under `/api/...` and are the single source of truth for data.
- **Auth** is a deliberate single-user stub (`backend/app/api/deps.py`). Google login is the intended design; don't build it unprompted (see `PLAN.md`, Deferred).
- **Migrations** via Alembic in `backend/alembic/`. Pytest never runs them; use the `new-migration` skill.
- **Ruff** rules are pinned in `backend/pyproject.toml`. Format only the files you touch; the repo-wide reformat is a pending standalone commit.
- **Tests**: update or add pytest (backend) / vitest (frontend) tests alongside feature changes. Add React Testing Library with the first component test.
- **Config** is env-driven (`.env` files) — no hard-coded secrets or URLs.

---

## Documentation

`docs/README.md` is the central docs index — the one place both agents and human developers
should be able to find everything (architecture, subsystem design docs, the decision-making
process, the subagent roster, how to explore the codebase structurally) without already knowing a
file exists. This file (`CLAUDE.md`) is always loaded automatically and doesn't need routing to;
`docs/README.md`'s job is bridging from here to everything else. It's also published as a hosted
mkdocs site (`mkdocs.yml`, `.github/workflows/docs.yml` — builds on every `docs/**` push to
`main`) for human browsing; agents should keep reading the raw files directly via `Read`/`Grep`
rather than fetching the hosted URL. Links inside `docs/README.md` that point outside `docs/`
(e.g. to this file, or to `backend/app/ai/README.md`) are full GitHub URLs rather than relative
paths, since mkdocs only serves the `docs/` folder — keep that convention for any new outbound
link added there.

`PLAN.md` (project status/roadmap) and `MEMORY.md` (full per-phase history) are a matched pair at
the repo root, split specifically to keep `PLAN.md` short: `PLAN.md` holds only the current
summary and what's still actionable; every phase's detailed Why/Ground truth/Design/Shipped
writeup lives in `MEMORY.md` instead. When a phase ships, its detail goes in `MEMORY.md`, with
only a one-line row added to `PLAN.md`'s Status table — don't let `PLAN.md` grow the
detailed writeups back in.

**Convention**: any new persistent doc file anywhere in the repo (`docs/*.md`, a new subdirectory
`README.md`, a new `.claude/agents/*.md`) gets linked from `docs/README.md` as part of that
phase's Concrete Steps — the same "update the doc" discipline `PLAN.md` already applies to
`docs/ARCHITECTURE.md`'s "what's not built yet" section, widened to cover the index itself. This
is process, not tooling — there's no CI to enforce it, so it depends on whoever's implementing a
phase actually doing it.

---

## graphify

This project has a knowledge graph at graphify-out/ with god nodes, community structure, and cross-file relationships.

Rules:
- For codebase questions, first run `graphify query "<question>"` when graphify-out/graph.json exists. Use `graphify path "<A>" "<B>"` for relationships and `graphify explain "<concept>"` for focused concepts. These return a scoped subgraph, usually much smaller than GRAPH_REPORT.md or raw grep output.
- If graphify-out/wiki/index.md exists, use it for broad navigation instead of raw source browsing.
- Read graphify-out/GRAPH_REPORT.md only for broad architecture review or when query/path/explain do not surface enough context.
- After modifying code, run `graphify update .` to keep the graph current (AST-only, no API cost).

---

## Skills

Project skills (`.claude/skills/`), used automatically when they match:

- `check` — run the gate and diagnose known failures.
- `dev-stack` — run the app, ports, data jobs, live-testing rules.
- `new-agent` — add an ADK agent, tool, or AI endpoint.
- `new-migration` — create and test an Alembic migration on throwaway Postgres.
- `ship-phase` — verify, record, and commit finished work.

Command:

- `/ponytail` (`.claude/commands/`) — Lazy senior dev mode. Enforces YAGNI, stdlib-first, shortest working diff. Use by default unless the task explicitly needs complexity.

## Subagent roster

`.claude/agents/` defines a project-specific "team" of subagents — Claude dispatches to the right one(s) automatically based on the task, matched against each agent's `description`. No manual invocation needed; this replaced an earlier set of manually-run `/mtg-*` slash commands and a `/bootstrap` coordinator for exactly that reason. Each agent reads `CLAUDE.md`/`PLAN.md` itself before acting, so this list stays short — see the agent file for the actual grounding and standards.

- `mtg-architect` — cross-cutting design/blueprint (module placement, API/data-model shape, phasing). Read-only; hands off implementation.
- `mtg-backend` — FastAPI routes, SQLModel models, schemas, services, Alembic migrations.
- `mtg-frontend` — React/TS pages, components, hooks, API client wiring.
- `mtg-devops` — Docker Compose, Dockerfiles, health checks, local dev environment.
- `mtg-integrations` — Scryfall API + the (deliberately stubbed) Google auth integration.
- `mtg-ai-engineer` — the ADK agent layer (`backend/app/ai/`): agents, tools, RAG, ingestion.
- `mtg-maths` — deck-statistics domain math (mana curve, draw odds, land counts, color balance).
- `mtg-em` — task breakdown, role routing, and status/priority audits against `PLAN.md`. Read-only; doesn't write code.
- `mtg-ux` — visual/interaction design and critique for the frontend, distinct from `mtg-frontend`'s implementation focus.
- `mtg-qa` — dedicated test coverage, edge-case hunting, and full-suite verification.
