"""media upload hardening

Revision ID: 20260608_0003
Revises: 20260608_0002
Create Date: 2026-06-08 09:00:00.000000
"""

from alembic import op
import sqlalchemy as sa


revision = "20260608_0003"
down_revision = "20260608_0002"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("mediafiles", sa.Column("size_bytes", sa.Integer(), nullable=True))
    op.add_column("mediafiles", sa.Column("gps_lat", sa.Float(), nullable=True))
    op.add_column("mediafiles", sa.Column("gps_lon", sa.Float(), nullable=True))


def downgrade() -> None:
    op.drop_column("mediafiles", "gps_lon")
    op.drop_column("mediafiles", "gps_lat")
    op.drop_column("mediafiles", "size_bytes")
