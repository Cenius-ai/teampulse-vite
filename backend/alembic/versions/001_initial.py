"""initial schema

Revision ID: 001
Revises:
Create Date: 2025-01-01 00:00:00.000000
"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "001"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "teams",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("name", sa.String(200), nullable=False),
        sa.Column("invite_code", sa.String(20), unique=True, nullable=False),
        sa.Column("created_by", sa.String(36), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )

    op.create_table(
        "users",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("email", sa.String(320), unique=True, nullable=False),
        sa.Column("password_hash", sa.String(128), nullable=False),
        sa.Column("name", sa.String(200), nullable=False),
        sa.Column("team_id", sa.String(36), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_users_email", "users", ["email"])
    op.create_index("ix_users_team_id", "users", ["team_id"])

    op.create_table(
        "checkins",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("user_id", sa.String(36), nullable=False),
        sa.Column("team_id", sa.String(36), nullable=False),
        sa.Column("mood", sa.Integer, nullable=False),
        sa.Column("note", sa.String(500), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("created_date", sa.String(10), nullable=False),
    )
    op.create_index("ix_checkins_user_id", "checkins", ["user_id"])
    op.create_index("ix_checkins_team_id", "checkins", ["team_id"])
    op.create_index("ix_checkins_created_date", "checkins", ["created_date"])

    # Foreign keys via batch mode for SQLite compatibility
    with op.batch_alter_table("users") as batch_op:
        batch_op.create_foreign_key("fk_users_team", "teams", ["team_id"], ["id"])

    with op.batch_alter_table("checkins") as batch_op:
        batch_op.create_foreign_key("fk_checkins_user", "users", ["user_id"], ["id"])
        batch_op.create_foreign_key("fk_checkins_team", "teams", ["team_id"], ["id"])
        batch_op.create_unique_constraint("uq_user_daily_checkin", ["user_id", "created_date"])


def downgrade() -> None:
    op.drop_table("checkins")
    op.drop_table("users")
    op.drop_table("teams")
