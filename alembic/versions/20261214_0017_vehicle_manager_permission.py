"""users.can_manage_vehicles：可分配的「车辆业务管理员」权限

Revision ID: 20261214_0017
Revises: 20260914_0016
Create Date: 2026-12-14
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy import inspect

revision: str = "20261214_0017"
down_revision: Union[str, None] = "20260914_0016"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    inspector = inspect(op.get_bind())
    if "users" in inspector.get_table_names():
        columns = {column["name"] for column in inspector.get_columns("users")}
        if "can_manage_vehicles" not in columns:
            op.add_column(
                "users",
                sa.Column("can_manage_vehicles", sa.Boolean(), nullable=False, server_default=sa.false()),
            )


def downgrade() -> None:
    inspector = inspect(op.get_bind())
    if "users" in inspector.get_table_names():
        columns = {column["name"] for column in inspector.get_columns("users")}
        if "can_manage_vehicles" in columns:
            op.drop_column("users", "can_manage_vehicles")
