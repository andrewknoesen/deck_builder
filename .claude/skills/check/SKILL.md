---
name: check
description: Run deck_builder's full quality gate (ruff, alembic heads, pytest, eslint, vitest, tsc + vite build) and diagnose failures. Use before calling any change done, before a commit or PR, or when asked whether the repo is healthy.
---

# Check

Run `bin/check.sh` (or `bin/check.sh backend` / `bin/check.sh frontend`). CI runs the same script, so
a local pass means CI passes, apart from the `migrations` job (see the `new-migration` skill).

It needs no Docker, database, or API keys. "Could not connect to a Chroma server" during pytest is
expected noise: the RAG singletons disable themselves.

## Known failure causes

| Symptom | Cause | Fix |
|---|---|---|
| Import hangs, or `TimeoutError: [Errno 60]` in `.venv` | iCloud evicted `.venv` files (the repo is under `~/Documents`). Confirm: `find backend/.venv -flags +dataless \| wc -l` | `cd backend && find .venv -mindepth 1 -delete; uv sync --frozen && xattr -w 'com.apple.fileprovider.ignore#P' 1 .venv` |
| Hundreds of new ruff findings | ruff's default rules changed | Rules are pinned in `backend/pyproject.toml`; don't mass-fix |
| `ImportError: partially initialized module` | Import cycle, usually `models` ↔ `services` | Put the type-only import under `TYPE_CHECKING` and quote the annotation |
| Multiple alembic heads | Two migrations share a parent | Re-point the newer one's `down_revision` |
| `uv sync` starts compiling aiohttp or watchdog | `.python-version` moved ahead of available wheels | Pin back to 3.13 |

Report real output. If a check was skipped or failed, say so.
