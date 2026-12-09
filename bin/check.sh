#!/bin/bash
# The one gate: everything CI runs, run locally. Usage: bin/check.sh [backend|frontend]
# Needs no Docker, database, or API keys. First run downloads the ~440MB embedding model.
set -euo pipefail
cd "$(dirname "$0")/.."

backend() (
  cd backend
  uv run --frozen ruff check .
  # Two heads means two migrations branched from the same parent.
  heads=$(uv run --frozen alembic heads)
  [ "$(grep -c . <<<"$heads")" -eq 1 ] || { echo "Multiple alembic heads:"; echo "$heads"; exit 1; }
  uv run --frozen pytest -q
)

frontend() (
  cd frontend
  npm run lint
  npm test
  npm run build
)

case "${1:-all}" in
  backend) backend ;;
  frontend) frontend ;;
  all) backend && frontend ;;
  *) echo "usage: bin/check.sh [backend|frontend]" >&2; exit 2 ;;
esac
