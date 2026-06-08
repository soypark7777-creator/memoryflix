from datetime import datetime
from enum import StrEnum

from sqlalchemy import Boolean, DateTime, Enum, ForeignKey, Integer, JSON, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class GrokJobStatus(StrEnum):
    pending = "pending"
    processing = "processing"
    completed = "completed"
    failed = "failed"


class GrokJob(Base):
    __tablename__ = "grok_jobs"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    family_id: Mapped[int] = mapped_column(ForeignKey("families.id"), nullable=False, index=True)
    status: Mapped[GrokJobStatus] = mapped_column(
        Enum(GrokJobStatus, native_enum=False), default=GrokJobStatus.pending, nullable=False
    )
    source_files: Mapped[list[int] | None] = mapped_column(JSON)
    prompt: Mapped[str | None] = mapped_column(Text)
    title_hint: Mapped[str | None] = mapped_column(String(200))
    mood: Mapped[str | None] = mapped_column(String(50))
    duration_target_sec: Mapped[int | None] = mapped_column(Integer)
    include_music: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    additional_prompt: Mapped[str | None] = mapped_column(Text)
    progress_percent: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    current_step: Mapped[str | None] = mapped_column(String(200))
    estimated_seconds: Mapped[int | None] = mapped_column(Integer)
    error_message: Mapped[str | None] = mapped_column(Text)
    member_id: Mapped[int] = mapped_column(ForeignKey("members.id"), nullable=False)
    result_movie_id: Mapped[int | None] = mapped_column(ForeignKey("movies.id"))
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime)
