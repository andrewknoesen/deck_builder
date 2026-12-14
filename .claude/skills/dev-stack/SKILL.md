---
name: dev-stack
description: Start, populate, and drive the deck_builder app locally (Docker Compose stack, data ingestion, ports, live verification). Use when asked to run, start, screenshot, or live-test the app, or when card search, tags, or AI answers come back empty.
---

# Run the app

Start the full stack with the Browser tool: `preview_start {name: "docker-stack"}` (`.claude/launch.json`).
The first build takes minutes. If `backend/.env` is missing, copy `backend/.env.example` and ask the user
to fill in `GOOGLE_API_KEY`. Never print `.env` contents.

| Service | Host | Inside compose |
|---|---|---|
| Frontend | http://localhost:5173 | `frontend:5173` |
| Backend | http://localhost:8080 (health: `/health`, API: `/api/v1`) | `backend:8000` |
| Postgres | `localhost:5433` | `db:5432` |
| Chroma | `localhost:8001` | `chromadb:8000` |

`frontend-dev` alone (Vite on the host) proxies to `:8000`, so set
`VITE_API_URL=http://localhost:8080/api/v1` when the backend is in Docker.

## Data

Startup runs migrations and rules ingestion only. Empty search, tags, or categories means the manual
jobs have not run on this database. Run them in this order, as
`docker compose exec backend uv run python -m app.ai.ingestion.<job>`:

| Job | What it does | Cost |
|---|---|---|
| `scryfall_ingestion` | ~118k cards and prices into Postgres | Free |
| `card_embedding_ingestion` | ~36k embeddings into Chroma | Free, slow |
| `theme_seed_ingestion` | 28 tag descriptions and card matches | **Gemini: one call per new tag** |
| `category_fallback_backfill` | Categories for cards the heuristic calls "Other" | Free, ~30 min |

All are safe to re-run.

## Rules

- `/ai/*` endpoints and `POST /tags/propose` call Gemini. Say how many calls you will make before testing.
- There is no delete-tag endpoint, so don't propose throwaway tags.
- The app is single-tenant (auth is a stub): test decks appear in the user's real account. Delete them.
- Stop every background wait or poll before you finish.
- Starting Docker Desktop also revives unrelated containers. Leave them alone.
