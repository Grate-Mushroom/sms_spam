"""align database column names

Revision ID: 501e9118ccca
Revises: b26ac90f7fcc
Create Date: 2026-12-20 19:36:01.197427

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '501e9118ccca'
down_revision: Union[str, Sequence[str], None] = 'b26ac90f7fcc'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.alter_column("users", "email", new_column_name="username")
    op.alter_column("users", "password_hash", new_column_name="hashed_password")
    op.alter_column("predictions", "message", new_column_name="input_data")
    op.alter_column("predictions", "label", new_column_name="prediction")
    op.execute("ALTER INDEX ix_users_email RENAME TO ix_users_username")


def downgrade() -> None:
    op.execute("ALTER INDEX ix_users_username RENAME TO ix_users_email")
    op.alter_column("predictions", "prediction", new_column_name="label")
    op.alter_column("predictions", "input_data", new_column_name="message")
    op.alter_column("users", "hashed_password", new_column_name="password_hash")
    op.alter_column("users", "username", new_column_name="email")

