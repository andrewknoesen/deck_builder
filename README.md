# MTG Deck Builder

A modern Magic: The Gathering deck-building application featuring Scryfall integration, AI-powered suggestions, and a robust FastAPI backend.

## 🚀 Tech Stack

### Backend
- **Framework:** [FastAPI](https://fastapi.tiangolo.com/)
- **Database:** [SQLModel](https://sqlmodel.tiangolo.com/) (SQLAlchemy + Pydantic)
- **Migrations:** [Alembic](https://alembic.sqlalchemy.org/)
- **Package Manager:** [uv](https://github.com/astral-sh/uv)
- **Primary Data Source:** [Scryfall API](https://scryfall.com/docs/api)

### Frontend
- **Framework:** [React](https://reactjs.org/) with [TypeScript](https://www.typescriptlang.org/)
- **Build Tool:** [Vite](https://vitejs.dev/)

### Infrastructure
- **Containerization:** [Docker](https://www.docker.com/) & [Docker Compose](https://docs.docker.com/compose/)

## 🛠️ Getting Started

### Prerequisites
- Docker and Docker Compose installed.

### Setup & Run
1. Clone the repository.
2. Spin up the entire stack:
   ```bash
   docker-compose up --build
   ```
3. The application will be available at:
   - Frontend: [http://localhost:5173](http://localhost:5173)
   - Backend API: [http://localhost:8080](http://localhost:8080)
   - API Docs: [http://localhost:8080/api/v1/docs](http://localhost:8080/api/v1/docs)

## 🧪 Testing

The backend includes a comprehensive test suite using `pytest` and `pytest-asyncio`, with a dedicated async SQLite test database.

To run every check locally (needs `uv` and Node):
```bash
./bin/check.sh
```

## 🏗️ Project Structure

- `backend/`: FastAPI application, models, and Scryfall services.
- `frontend/`: React frontend with modern UI components.
- `docker-compose.yml`: Orchestrates the backend, frontend, and database volumes.
- `bin/`: Helper utility scripts for development and orchestration.
- `docs/`: Architecture diagrams, technical specifications, and design documents — start at
  [`docs/README.md`](docs/README.md), the central index for everything in this repo.
- `references/`: Local scratch space for reference materials (gitignored). The MTG comprehensive
  rules text is fetched automatically at ingestion time by
  `backend/app/ai/ingestion/rules_ingestion.py` — nothing here needs to be committed.
- `.claude/`: Claude Code agents, skills, commands and hooks — see `CLAUDE.md`.

## 🛠️ Utility Scripts

The project includes several helper scripts in the `bin/` directory to simplify common tasks:

- **Quality gate:** `./bin/check.sh` runs everything CI runs (lint, migrations graph, tests, build).
- **Full Stack:**
  - `./bin/start-compose.sh`: Start the entire application using Docker Compose.
  - `./bin/dev.sh`: Centralized script for various dev workflows.
- **Backend:**
  - `./bin/backend-dev.sh`: Start the backend development server.
  - `./bin/backend-test.sh`: Run backend tests.
  - `./bin/backend-lint.sh`: Run linter (Ruff) on backend code.
  - `./bin/backend-format.sh`: Format backend code.
- **Frontend:**
  - `./bin/frontend-dev.sh`: Start the frontend development server.

## 🔑 Key Features

- **Live Scryfall Search:** Proxy API to fetch real card data directly from Scryfall.
- **Deck Management:** Create, read, and manage MTG decks (Postgres in prod, async SQLite in
  tests — see `docker-compose.yml`/`backend/app/core/config.py`).
- **Async Implementation:** Full async/await stack for high performance.
- **AI Suggestions:** A deck advisor agent (keyword + semantic card search, mana-curve/legality
  aware) and a rules-lookup agent, both shipped and live-verified — see `docs/README.md`.
- **Practice Mode:** Branching-tree goldfishing simulator — single or two-deck, manual
  hand/battlefield/life/mana tracking, session outcome analytics.
- **MCP server:** Exposes the AI tools above to external MCP clients over stdio — see
  `docs/mcp_server.md`.