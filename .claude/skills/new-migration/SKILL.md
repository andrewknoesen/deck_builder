---
name: new-migration
description: Create, test, and review an Alembic migration for deck_builder against a throwaway Postgres. Use whenever a SQLModel table, column, index, or foreign key changes.
---

# New migration

Pytest uses SQLite `create_all` and never runs migrations, so a green suite proves nothing here.

1. Change the model. A new model module must also be imported in `backend/app/models/__init__.py`.
   Nullable or server-defaulted columns only, unless a backfill is planned.
2. Start a throwaway database. Never test against the compose `db` volume; it holds real decks.
   ```bash
   docker run -d --rm --name mig-test -e POSTGRES_PASSWORD=postgres -e POSTGRES_DB=deck_builder -p 55439:5432 postgres:18-alpine
   ```
3. From `backend/`, with `DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:55439/deck_builder`:
   ```bash
   uv run alembic upgrade head
   uv run alembic revision --autogenerate -m "describe the change"
   ```
4. Read the generated file. Reject any drop you did not ask for. Declare hand-written indexes on the
   model (see `Card.__table_args__`) so autogenerate stops proposing to drop them.
   Don't import app code into the migration: it must keep working after that code changes.
   (`e7a9c2b1d4f6` breaks this rule; copy literals instead.)
5. Round-trip, then check for drift: `upgrade head`, `downgrade -1`, `upgrade head`, `alembic check`.
   Expect "No new upgrade operations detected". CI's `migrations` job repeats the upgrade and check.
6. `docker stop mig-test`.

Two real bugs to avoid: foreign keys without `ondelete` (deck delete returned 500), and timezone-aware
datetimes that behave differently on SQLite and Postgres.
