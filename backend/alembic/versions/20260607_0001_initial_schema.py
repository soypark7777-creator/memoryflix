"""initial schema

Revision ID: 20260607_0001
Revises:
Create Date: 2026-06-07 00:00:00.000000
"""
from alembic import op
import sqlalchemy as sa

revision = "20260607_0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "families",
        sa.Column("id", sa.BigInteger(), primary_key=True, autoincrement=True),
        sa.Column("family_name", sa.String(100), nullable=False),
        sa.Column("invite_code", sa.String(20), nullable=False, unique=True),
        sa.Column("created_at", sa.DateTime(), server_default=sa.func.now(), nullable=False),
    )
    op.create_index("ix_families_invite_code", "families", ["invite_code"])

    op.create_table(
        "members",
        sa.Column("id", sa.BigInteger(), primary_key=True, autoincrement=True),
        sa.Column("family_id", sa.BigInteger(), sa.ForeignKey("families.id"), nullable=False),
        sa.Column("email", sa.String(255), nullable=False, unique=True),
        sa.Column("password_hash", sa.String(255), nullable=False),
        sa.Column("display_name", sa.String(50), nullable=False),
        sa.Column("role", sa.String(30)),
        sa.Column("birth_year", sa.Integer()),
        sa.Column("avatar_url", sa.String(500)),
        sa.Column("is_admin", sa.Boolean(), server_default=sa.false(), nullable=False),
        sa.Column("large_text_mode", sa.Boolean(), server_default=sa.false(), nullable=False),
        sa.Column("created_at", sa.DateTime(), server_default=sa.func.now(), nullable=False),
    )
    op.create_index("ix_members_family_id", "members", ["family_id"])
    op.create_index("ix_members_email", "members", ["email"])

    op.create_table(
        "movies",
        sa.Column("id", sa.BigInteger(), primary_key=True, autoincrement=True),
        sa.Column("family_id", sa.BigInteger(), sa.ForeignKey("families.id"), nullable=False),
        sa.Column("title", sa.String(200), nullable=False),
        sa.Column("description", sa.Text()),
        sa.Column("video_url", sa.String(500)),
        sa.Column("poster_url", sa.String(500)),
        sa.Column("duration_sec", sa.Integer()),
        sa.Column("event_date", sa.Date()),
        sa.Column("location", sa.String(200)),
        sa.Column("category", sa.String(50)),
        sa.Column("grok_generated", sa.Boolean(), server_default=sa.false(), nullable=False),
        sa.Column("created_by", sa.BigInteger(), sa.ForeignKey("members.id")),
        sa.Column("created_at", sa.DateTime(), server_default=sa.func.now(), nullable=False),
    )
    op.create_index("ix_movies_family_id", "movies", ["family_id"])

    op.create_table(
        "movie_people",
        sa.Column("movie_id", sa.BigInteger(), sa.ForeignKey("movies.id"), primary_key=True),
        sa.Column("member_id", sa.BigInteger(), sa.ForeignKey("members.id"), primary_key=True),
    )

    op.create_table(
        "mediafiles",
        sa.Column("id", sa.BigInteger(), primary_key=True, autoincrement=True),
        sa.Column("family_id", sa.BigInteger(), sa.ForeignKey("families.id"), nullable=False),
        sa.Column("uploaded_by", sa.BigInteger(), sa.ForeignKey("members.id"), nullable=False),
        sa.Column("file_type", sa.Enum("photo", "video", name="mediafiletype"), nullable=False),
        sa.Column("url", sa.String(500), nullable=False),
        sa.Column("thumbnail_url", sa.String(500)),
        sa.Column("taken_at", sa.DateTime()),
        sa.Column("uploaded_at", sa.DateTime(), server_default=sa.func.now(), nullable=False),
    )
    op.create_index("ix_mediafiles_family_id", "mediafiles", ["family_id"])

    op.create_table(
        "likes",
        sa.Column("movie_id", sa.BigInteger(), sa.ForeignKey("movies.id"), primary_key=True),
        sa.Column("member_id", sa.BigInteger(), sa.ForeignKey("members.id"), primary_key=True),
        sa.Column("liked_at", sa.DateTime(), server_default=sa.func.now(), nullable=False),
    )

    op.create_table(
        "feedbacks",
        sa.Column("id", sa.BigInteger(), primary_key=True, autoincrement=True),
        sa.Column("movie_id", sa.BigInteger(), sa.ForeignKey("movies.id"), nullable=False),
        sa.Column("member_id", sa.BigInteger(), sa.ForeignKey("members.id"), nullable=False),
        sa.Column("content", sa.Text()),
        sa.Column("audio_url", sa.String(500)),
        sa.Column("created_at", sa.DateTime(), server_default=sa.func.now(), nullable=False),
    )
    op.create_index("ix_feedbacks_movie_id", "feedbacks", ["movie_id"])

    op.create_table(
        "grok_jobs",
        sa.Column("id", sa.BigInteger(), primary_key=True, autoincrement=True),
        sa.Column("family_id", sa.BigInteger(), sa.ForeignKey("families.id"), nullable=False),
        sa.Column("status", sa.Enum("pending", "processing", "completed", "failed", name="grokjobstatus"), nullable=False),
        sa.Column("source_files", sa.JSON()),
        sa.Column("prompt", sa.Text()),
        sa.Column("result_movie_id", sa.BigInteger(), sa.ForeignKey("movies.id")),
        sa.Column("created_at", sa.DateTime(), server_default=sa.func.now(), nullable=False),
        sa.Column("completed_at", sa.DateTime()),
    )
    op.create_index("ix_grok_jobs_family_id", "grok_jobs", ["family_id"])

    op.create_table(
        "tags",
        sa.Column("id", sa.BigInteger(), primary_key=True, autoincrement=True),
        sa.Column("family_id", sa.BigInteger(), sa.ForeignKey("families.id"), nullable=False),
        sa.Column("name", sa.String(50), nullable=False),
    )
    op.create_index("ix_tags_family_id", "tags", ["family_id"])

    op.create_table(
        "movie_tags",
        sa.Column("movie_id", sa.BigInteger(), sa.ForeignKey("movies.id"), primary_key=True),
        sa.Column("tag_id", sa.BigInteger(), sa.ForeignKey("tags.id"), primary_key=True),
    )


def downgrade() -> None:
    op.drop_table("movie_tags")
    op.drop_index("ix_tags_family_id", table_name="tags")
    op.drop_table("tags")
    op.drop_index("ix_grok_jobs_family_id", table_name="grok_jobs")
    op.drop_table("grok_jobs")
    op.drop_index("ix_feedbacks_movie_id", table_name="feedbacks")
    op.drop_table("feedbacks")
    op.drop_table("likes")
    op.drop_index("ix_mediafiles_family_id", table_name="mediafiles")
    op.drop_table("mediafiles")
    op.drop_table("movie_people")
    op.drop_index("ix_movies_family_id", table_name="movies")
    op.drop_table("movies")
    op.drop_index("ix_members_email", table_name="members")
    op.drop_index("ix_members_family_id", table_name="members")
    op.drop_table("members")
    op.drop_index("ix_families_invite_code", table_name="families")
    op.drop_table("families")
