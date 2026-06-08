from pydantic import BaseModel

from app.schemas.movie import MovieSummary


class MemberStats(BaseModel):
    most_viewed_category: str | None = None
    total_views: int = 0
    total_likes_given: int = 0
    total_feedbacks_written: int = 0
    last_viewed_movie: MovieSummary | None = None
