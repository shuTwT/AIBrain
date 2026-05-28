"""add updated_at columns to chat_messages, team_members, kb_members"""
from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects.postgresql import UUID

revision: str = "002_add_updated_at_columns"
down_revision: str | None = "001_initial"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade():
    for table in ("chat_messages", "team_members", "kb_members"):
        op.add_column(
            table,
            sa.Column(
                "updated_at",
                sa.DateTime(timezone=True),
                server_default=sa.func.now(),
                nullable=True,
            ),
        )

        op.execute(
            f"UPDATE {table} SET updated_at = created_at WHERE updated_at IS NULL"
        )

        op.alter_column(table, "updated_at", nullable=False)


def downgrade():
    for table in ("chat_messages", "team_members", "kb_members"):
        op.drop_column(table, "updated_at")
