from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.exceptions import MovieNotFoundError
from app.models.member import Member
from app.models.movie_view import MovieView
from app.schemas.common import SuccessResponse
from app.schemas.movie import ViewCreate, ViewOut
from app.services.movie_service import get_movie_or_none
from app.services.permission_service import ensure_same_family

router = APIRouter(prefix="/api/movies", tags=["views"])


@router.post("/{movie_id}/view", response_model=SuccessResponse[ViewOut])
def record_view(
    movie_id: int,
    payload: ViewCreate,
    current_user: Annotated[Member, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> SuccessResponse[ViewOut]:
    movie = get_movie_or_none(db, movie_id)
    if movie is None:
        raise MovieNotFoundError(movie_id)
    ensure_same_family(current_user, movie.family_id)

    view = MovieView(
        movie_id=movie_id,
        member_id=current_user.id,
        watched_seconds=payload.watched_seconds,
        completed=payload.completed,
    )
    db.add(view)
    db.commit()
    db.refresh(view)
    return SuccessResponse(
        data=ViewOut(
            movie_id=movie_id,
            watched_seconds=view.watched_seconds,
            completed=view.completed,
            viewed_at=view.viewed_at,
        )
    )
