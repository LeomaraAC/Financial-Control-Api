"""Add date column to transactions.

Revision ID: 20260522_01
Revises: 20260520_01
Create Date: 2026-05-22 00:00:00
"""

from __future__ import annotations

from alembic import op
import sqlalchemy as sa

revision = "20260522_01"
down_revision = "20260520_01"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "transactions",
        sa.Column(
            "date",
            sa.Date(),
            nullable=False,
            server_default=sa.text("CURRENT_DATE"),
        ),
    )
    op.alter_column("transactions", "date", server_default=None)


def downgrade() -> None:
    op.drop_column("transactions", "date")