"""create players

Revision ID: 1c4f62f994ea
Revises:
Create Date: 2026-12-31 16:27:11.218264

"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "1c4f62f994ea"
down_revision: str | Sequence[str] | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_table(
        "players",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("first_name", sa.String(), nullable=False),
        sa.Column("last_name", sa.String(), nullable=False),
        sa.Column(
            "position",
            sa.Enum(
                "PG",
                "SG",
                "SF",
                "PF",
                "C",
                name="ck_players_position",
                native_enum=False,
                create_constraint=True,
            ),
            nullable=False,
        ),
        sa.Column("jersey_number", sa.Integer(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint("btrim(first_name) <> ''", name="ck_players_first_name"),
        sa.CheckConstraint("btrim(last_name) <> ''", name="ck_players_last_name"),
        sa.CheckConstraint("jersey_number BETWEEN 0 AND 99", name="ck_players_jersey_number"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_players_created_at_id", "players", ["created_at", "id"], unique=False)


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_index("ix_players_created_at_id", table_name="players")
    op.drop_table("players")
