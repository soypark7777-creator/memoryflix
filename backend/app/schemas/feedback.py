from datetime import datetime

from pydantic import BaseModel

from app.schemas.member import MemberSummary
from app.schemas.movie import MovieSummary


class FeedbackCreate(BaseModel):
    content: str | None = None
    audio_url: str | None = None


class FeedbackOut(BaseModel):
    id: int
    content: str | None = None
    audio_url: str | None = None
    member: MemberSummary
    created_at: datetime


class FeedbackList(BaseModel):
    items: list[FeedbackOut]


class FamilyFeedbackOut(FeedbackOut):
    movie: MovieSummary


class FamilyFeedbackList(BaseModel):
    items: list[FamilyFeedbackOut]
    page: int
    size: int
    total: int
    has_next: bool
