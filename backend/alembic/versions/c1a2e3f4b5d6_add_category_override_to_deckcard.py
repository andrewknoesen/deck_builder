"""add category_override to deckcard

Revision ID: c1a2e3f4b5d6
Revises: a25e3581bca7
Create Date: 2026-09-13 00:00:00.000000

"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "c1a2e3f4b5d6"
down_revision: str | Sequence[str] | None = "a25e3581bca7"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Upgrade schema."""
    op.add_column(
        "deckcard", sa.Column("category_override", sa.String(), nullable=True)
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_column("deckcard", "category_override")
