"""grok job infra

Revision ID: 20260608_0004
Revises: 20260608_0003
Create Date: 2026-06-08 11:00:00.000000
"""

from alembic import op
import sqlalchemy as sa


revision = "20260608_0004"
down_revision = "20260608_0003"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("grok_jobs", sa.Column("title_hint", sa.String(length=200), nullable=True))
    op.add_column("grok_jobs", sa.Column("mood", sa.String(length=50), nullable=True))
    op.add_column("grok_jobs", sa.Column("duration_target_sec", sa.Integer(), nullable=True))
    op.add_column("grok_jobs", sa.Column("include_music", sa.Boolean(), nullable=False, server_default=sa.true()))
    op.add_column("grok_jobs", sa.Column("additional_prompt", sa.Text(), nullable=True))
    op.add_column("grok_jobs", sa.Column("progress_percent", sa.Integer(), nullable=False, server_default="0"))
    op.add_column("grok_jobs", sa.Column("current_step", sa.String(length=200), nullable=True))
    op.add_column("grok_jobs", sa.Column("estimated_seconds", sa.Integer(), nullable=True))
    op.add_column("grok_jobs", sa.Column("error_message", sa.Text(), nullable=True))
    op.add_column("grok_jobs", sa.Column("member_id", sa.BigInteger(), nullable=True))
    op.create_foreign_key("fk_grok_jobs_member_id_members", "grok_jobs", "members", ["member_id"], ["id"])
    op.execute(
        """
        UPDATE grok_jobs gj
        JOIN (
            SELECT family_id, MIN(id) AS member_id
            FROM members
            GROUP BY family_id
        ) m ON m.family_id = gj.family_id
        SET gj.member_id = m.member_id
        WHERE gj.member_id IS NULL
        """
    )
    op.alter_column("grok_jobs", "member_id", existing_type=sa.BigInteger(), nullable=False)


def downgrade() -> None:
    op.drop_constraint("fk_grok_jobs_member_id_members", "grok_jobs", type_="foreignkey")
    op.drop_column("grok_jobs", "member_id")
    op.drop_column("grok_jobs", "error_message")
    op.drop_column("grok_jobs", "estimated_seconds")
    op.drop_column("grok_jobs", "current_step")
    op.drop_column("grok_jobs", "progress_percent")
    op.drop_column("grok_jobs", "additional_prompt")
    op.drop_column("grok_jobs", "include_music")
    op.drop_column("grok_jobs", "duration_target_sec")
    op.drop_column("grok_jobs", "mood")
    op.drop_column("grok_jobs", "title_hint")
