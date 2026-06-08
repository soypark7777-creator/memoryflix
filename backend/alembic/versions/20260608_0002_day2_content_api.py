"""day2 content api

Revision ID: 20260608_0002
Revises: 20260607_0001
Create Date: 2026-06-08 00:00:00.000000
"""
from alembic import op
import sqlalchemy as sa

revision = "20260608_0002"
down_revision = "20260607_0001"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "movie_views",
        sa.Column("id", sa.BigInteger(), primary_key=True, autoincrement=True),
        sa.Column("movie_id", sa.BigInteger(), sa.ForeignKey("movies.id"), nullable=False),
        sa.Column("member_id", sa.BigInteger(), sa.ForeignKey("members.id"), nullable=False),
        sa.Column("watched_seconds", sa.Integer(), server_default="0", nullable=False),
        sa.Column("completed", sa.Boolean(), server_default=sa.false(), nullable=False),
        sa.Column("viewed_at", sa.DateTime(), server_default=sa.func.now(), nullable=False),
    )
    op.create_index("ix_movie_views_movie_id", "movie_views", ["movie_id"])
    op.create_index("ix_movie_views_member_id", "movie_views", ["member_id"])
    op.create_index("ix_movies_category", "movies", ["category"])
    op.create_index("ix_movies_event_date", "movies", ["event_date"])


def downgrade() -> None:
    op.drop_index("ix_movies_event_date", table_name="movies")
    op.drop_index("ix_movies_category", table_name="movies")
    op.drop_index("ix_movie_views_member_id", table_name="movie_views")
    op.drop_index("ix_movie_views_movie_id", table_name="movie_views")
    op.drop_table("movie_views")
