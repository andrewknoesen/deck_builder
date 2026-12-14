# deck_builder — Plan

Full per-phase detail (Why/Ground truth/Design/Interview outcome/Concrete steps/Shipped writeups)
lives in [`MEMORY.md`](MEMORY.md), not here — this file keeps only the current summary below and
what's still actionable (`## Next up`, `## Deferred`).

## Status

One row per phase. Details, reasoning and deviations are in `MEMORY.md` under the same phase number.

| Phase | What | State |
|---|---|---|
| 0 | Repo cleanup | Shipped 2026-07-08 |
| 1 | AI deck advisor | Shipped 2026-07-26 |
| 2 | Deck import | Shipped 2026-07-08 |
| 3a | Goldfish action log and branching tree | Shipped 2026-07-26 |
| 3b | Assisted goldfish simulator | Shipped 2026-07-26 |
| 3c | Rules-aware simulator | **Parked** 2026-08-12 (user decision, no trigger) |
| 3d | Two-deck goldfishing | Shipped 2026-08-11 |
| 4 | Scryfall bulk ingestion | Shipped 2026-07-27, run by hand; scheduling deferred |
| 5 | AI semantic card search | Shipped 2026-08-12 |
| 6 | Per-card synergy lookup | Shipped 2026-08-16 |
| 7 | Goldfish session analytics | Shipped 2026-08-15 |
| 8 | Mana-spent tracker | Shipped 2026-08-23 |
| 9 | MCP server (stdio) | Shipped 2026-08-23 |
| 10 | Docs wiki | Shipped 2026-08-23 |
| 11 | De-genericized icons | Shipped 2026-08-23 |
| 12 | Card search fix (cache miss falls back to Scryfall) | Built and verified 2026-09-12 |
| 13 | Prices and buy links | Built and verified 2026-09-13 |
| 14 | Functional card categories with override | Built and verified 2026-09-13 |
| 15 | Format staples | **Parked**: UI shell on mock data, no licensed data source found |
| 16 | Collection-aware advisor (owned cards first) | Built and verified 2026-09-13 |
| 17 | Deck primer agent | Built and verified 2026-09-13 |
| 18 | Rules judge in Practice Mode | Built and verified 2026-09-13 |
| 19 | Thematic tags and category fallback | Built and verified 2026-09-13 |
| 20 | Collection-aware "what to add next" | **Blocked** on Phase 15 |

## Next up

Known issues nobody has picked up yet:

- **Tag match quality**: "Aristocrats" matches cards with that word in their name ahead of real
  sacrifice payoffs. Possible fix: weight the description over the bare tag name when embedding.
- **Price and ownership are per printing**: the advisor can quote a different printing's price than the
  copy owned. Needs a cheapest-printing-by-name lookup.
- **Staples panel shows mock data** to users (`frontend/src/mocks/staples.ts`).
- **No delete-tag endpoint**: a test tag ("Ponytail QA Test Tag Zzyx") is stuck in the tag table.
- **Dead code**: `SearchCard.tsx` is not rendered anywhere.
- **Practice Mode header** overflows at 375px wide.
- **Frontend component tests**: vitest covers pure functions only; React Testing Library is not set up.
- **Formatting**: 41 backend files predate `ruff format`. Reformat in one standalone commit, then add
  `ruff format --check` to `bin/check.sh`.

---

## Deferred (explicit choice, not an oversight)

Production-readiness was considered and deliberately deprioritized behind feature work. Recorded
here so it isn't forgotten, not because it's next:

- **Real auth**: `POST /auth/login` is a placeholder; `get_current_user`
  (`backend/app/api/deps.py`) ignores any bearer token entirely and always returns the first `User`
  row in the DB (auto-creating one if none exists). The frontend's "Sign In" button
  (`MainLayout.tsx`) calls `login("mock-jwt-token")` — a hardcoded string, no real Google OAuth
  flow exists yet. Net effect: **the app is currently single-tenant** — every browser/session
  shares the same one user's decks/collection/goldfish data, not just "auth is unverified."
  `docs/auth_specs.md` has the unimplemented design. **Explicitly gated on the user's own
  judgment**, confirmed 2026-08-04: release to friends/family happens whenever they personally deem
  the app "complete and finished," not on a fixed date — real auth is a pre-release blocker at that
  point, not something to build proactively before then.
- **Deployment target**: no `fly.toml`/`render.yaml`/Procfile/etc. anywhere — `docker-compose.yml`
  is local-dev only. Nothing to change until there's a decision on where this actually runs.
- **Stored `cmc` column on `Card`**: raised 2026-08-23 during Phase 8 review — Phase 8 deliberately
  kept mana value as parsed-on-write from `Card.mana_cost` (via `calculate_cmc`) rather than adding
  a stored numeric column, since a migration + backfill + threading `cmc` through three
  card-persistence call sites (`decks.py`, `collection.py`, `scryfall_ingestion.py`) wasn't worth it
  just to save a cheap string parse done once per `cast` action. User flagged a real future reason
  this calculus could change: a stored `cmc` is something **agents would want to reference directly**
  once the app starts using agents to build/suggest decks (cheaper for an agent to filter/sort/reason
  over than re-parsing `mana_cost` per candidate card). Not needed yet — no such agent capability
  exists today. Revisit if/when an agent-driven deck-building feature is actually scoped, not before.
