"""add labels tables (category, tag, cardtheme) and category_fallback to card

Revision ID: e7a9c2b1d4f6
Revises: c1a2e3f4b5d6
Create Date: 2026-09-13 00:00:00.000000

"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op
from app.services.categorize import CATEGORY_SEED_DATA

# revision identifiers, used by Alembic.
revision: str = "e7a9c2b1d4f6"
down_revision: str | Sequence[str] | None = "c1a2e3f4b5d6"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Upgrade schema."""
    category_table = op.create_table(
        "category",
        sa.Column("name", sa.String(), nullable=False),
        sa.Column("description", sa.String(), nullable=False),
        sa.Column("display_order", sa.Integer(), nullable=False),
        sa.PrimaryKeyConstraint("name"),
    )
    op.bulk_insert(
        category_table,
        [
            {"name": name, "description": description, "display_order": order}
            for name, description, order in CATEGORY_SEED_DATA
        ],
    )

    op.create_table(
        "tag",
        sa.Column("name", sa.String(), nullable=False),
        sa.Column("description", sa.String(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.PrimaryKeyConstraint("name"),
    )
    # Tag rows are NOT seeded here -- that happens via the separate,
    # re-runnable app/ai/ingestion/theme_seed_ingestion.py script (it needs
    # real describer-agent calls, not something a migration can do).

    op.create_table(
        "cardtheme",
        sa.Column("card_name", sa.String(), nullable=False),
        sa.Column("tag_name", sa.String(), nullable=False),
        sa.Column("distance", sa.Float(), nullable=False),
        sa.ForeignKeyConstraint(["tag_name"], ["tag.name"]),
        sa.PrimaryKeyConstraint("card_name", "tag_name"),
    )

    op.add_column("card", sa.Column("category_fallback", sa.String(), nullable=True))


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_column("card", "category_fallback")
    op.drop_table("cardtheme")
    op.drop_table("tag")
    op.drop_table("category")
