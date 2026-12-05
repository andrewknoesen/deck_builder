---
name: ship-phase
description: Close out a finished deck_builder feature or phase - verify, record it in MEMORY.md and PLAN.md, refresh docs, and prepare the commit/PR. Use when a phase or feature is finished, or when asked to wrap up, ship, or commit feature work.
---

# Ship a phase

This exists because Phases 12-19 were built, verified, and then left uncommitted and unrecorded for
eleven weeks. A phase is not shipped until every step below is done.

1. Run the `check` skill. If models changed, also the `new-migration` skill.
2. Verify in the running app (the `dev-stack` skill) and note what was actually exercised.
3. `MEMORY.md`: add `## Phase N — Title (shipped, YYYY-MM-DD)` after the last phase, before the Phase 0
   archive: why, what was built, deviations, how it was verified, known limitations.
4. `PLAN.md`: update the row in the Status table. One line. Anything left over goes in Deferred.
5. Docs that describe what changed: CLAUDE.md (agents, routes), `docs/ARCHITECTURE.md` (API table and
   "not built yet"), `backend/app/ai/README.md`. New doc files get linked from `docs/README.md`.
6. `graphify update .`
7. Clean up: test rows, background processes, throwaway containers.
8. Branch if on `main`, then one commit per phase (`feat:` / `fix:` / `docs:`). Never use `git add -A`;
   review `git status` first. Commit and push only when the user has asked. If they have not, end by
   asking, and say plainly that the work is uncommitted.
