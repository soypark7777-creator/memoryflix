from datetime import datetime

from pydantic import BaseModel, Field, field_validator

from app.models.grok_job import GrokJobStatus


VALID_MOODS = {"warm", "nostalgic", "playful", "cinematic", "quiet"}


class GrokGenerateRequest(BaseModel):
    title_hint: str | None = Field(default=None, max_length=200)
    media_ids: list[int] = Field(default_factory=list)
    mood: str | None = "warm"
    duration_target_sec: int | None = Field(default=240, ge=30, le=900)
    include_music: bool = True
    additional_prompt: str | None = None

    @field_validator("mood")
    @classmethod
    def check_mood(cls, value: str | None) -> str | None:
        if value and value not in VALID_MOODS:
            raise ValueError(f"mood must be one of {sorted(VALID_MOODS)}")
        return value


class GrokJobOut(BaseModel):
    job_id: int
    title_hint: str | None = None
    status: GrokJobStatus
    progress_percent: int
    current_step: str | None = None
    estimated_seconds: int | None = None
    estimated_remaining_seconds: int | None = None
    result_movie_id: int | None = None
    error_message: str | None = None
    created_at: datetime
    completed_at: datetime | None = None


class GrokJobCreateOut(BaseModel):
    job_id: int
    status: GrokJobStatus
    estimated_seconds: int | None = None
    created_at: datetime


class GrokJobList(BaseModel):
    items: list[GrokJobOut]
    page: int
    size: int
    total: int
    has_next: bool


class GrokJobStatusUpdate(BaseModel):
    status: GrokJobStatus
    progress_percent: int | None = Field(default=None, ge=0, le=100)
    current_step: str | None = Field(default=None, max_length=200)
    estimated_seconds: int | None = Field(default=None, ge=0)
    result_movie_id: int | None = None
    error_message: str | None = None
