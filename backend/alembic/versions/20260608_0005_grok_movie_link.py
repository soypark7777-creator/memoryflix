"""Add Grok job link to movies.

Revision ID: 20260608_0005
Revises: 20260608_0004
Create Date: 2026-06-08
"""

from alembic import op
import sqlalchemy as sa


revision = "20260608_0005"
down_revision = "20260608_0004"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("movies", sa.Column("grok_job_id", sa.Integer(), nullable=True))
    op.create_index("ix_movies_grok_job_id", "movies", ["grok_job_id"])


def downgrade() -> None:
    op.drop_index("ix_movies_grok_job_id", table_name="movies")
    op.drop_column("movies", "grok_job_id")
