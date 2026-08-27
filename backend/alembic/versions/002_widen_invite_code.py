"""widen invite_code column for token_urlsafe values

Revision ID: 002
Revises: 001
Create Date: 2025-01-02 00:00:00.000000
"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "002"
down_revision: Union[str, None] = "001"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    with op.batch_alter_table("teams") as batch_op:
        batch_op.alter_column(
            "invite_code",
            existing_type=sa.String(20),
            type_=sa.String(32),
            existing_nullable=False,
            existing_unique=True,
        )


def downgrade() -> None:
    with op.batch_alter_table("teams") as batch_op:
        batch_op.alter_column(
            "invite_code",
            existing_type=sa.String(32),
            type_=sa.String(20),
            existing_nullable=False,
            existing_unique=True,
        )
