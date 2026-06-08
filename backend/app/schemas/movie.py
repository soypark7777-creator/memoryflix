from datetime import date, datetime

from pydantic import BaseModel, Field

from app.schemas.member import MemberSummary


class TagOut(BaseModel):
    id: int
    name: str
    movie_count: int | None = None


class MovieCreate(BaseModel):
    title: str
    description: str | None = None
    video_url: str | None = None
    poster_url: str | None = None
    duration_sec: int | None = None
    event_date: date | None = None
    location: str | None = None
    category: str | None = None
    tags: list[str] = Field(default_factory=list)
    people_ids: list[int] = Field(default_factory=list)


class MovieUpdate(BaseModel):
    title: str | None = None
    description: str | None = None
    video_url: str | None = None
    poster_url: str | None = None
    duration_sec: int | None = None
    event_date: date | None = None
    location: str | None = None
    category: str | None = None
    tags: list[str] | None = None
    people_ids: list[int] | None = None


class MovieSummary(BaseModel):
    id: int
    title: str
    poster_url: str | None = None
    duration_sec: int | None = None
    progress_sec: int | None = None
    event_date: date | None = None
    category: str | None = None
    people: list[MemberSummary] = Field(default_factory=list)
    like_count: int = 0
    feedback_count: int = 0
    is_liked_by_me: bool = False
    created_at: datetime | None = None


class MovieStats(BaseModel):
    like_count: int = 0
    feedback_count: int = 0
    view_count: int = 0
    is_liked_by_me: bool = False


class MovieDetail(BaseModel):
    id: int
    title: str
    description: str | None = None
    poster_url: str | None = None
    video_url: str | None = None
    duration_sec: int | None = None
    event_date: date | None = None
    location: str | None = None
    category: str | None = None
    tags: list[str] = Field(default_factory=list)
    people: list[MemberSummary] = Field(default_factory=list)
    grok_generated: bool = False
    created_by: MemberSummary | None = None
    created_at: datetime
    stats: MovieStats
    related_movies: list[MovieSummary] = Field(default_factory=list)


class HomeSection(BaseModel):
    key: str
    title: str
    subtitle: str | None = None
    movies: list[MovieSummary] = Field(default_factory=list)


class HomeResponse(BaseModel):
    sections: list[HomeSection]


class MovieSearchResponse(BaseModel):
    items: list[MovieSummary]
    page: int
    size: int
    total: int
    has_next: bool


class MovieHistoryItem(BaseModel):
    movie: MovieSummary
    progress_sec: int
    watched_at: datetime


class MovieHistoryResponse(BaseModel):
    items: list[MovieHistoryItem]
    page: int
    size: int
    total: int
    has_next: bool


class RelatedMoviesResponse(BaseModel):
    items: list[MovieSummary]


class ViewCreate(BaseModel):
    watched_seconds: int = 0
    completed: bool = False


class ViewOut(BaseModel):
    movie_id: int
    watched_seconds: int
    completed: bool
    viewed_at: datetime


class ResumeOut(BaseModel):
    movie_id: int
    watched_seconds: int = 0
    completed: bool = False
    viewed_at: datetime | None = None
