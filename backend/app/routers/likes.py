from typing import Annotated

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.exceptions import MovieNotFoundError
from app.models.like import Like
from app.models.member import Member
from app.schemas.common import SuccessResponse
from app.services.movie_service import get_movie_or_none
from app.services.permission_service import ensure_same_family

router = APIRouter(prefix="/api/movies", tags=["likes"])


class LikeToggleResult(BaseModel):
    is_liked: bool
    like_count: int


@router.post("/{movie_id}/like", response_model=SuccessResponse[LikeToggleResult])
def toggle_like(
    movie_id: int,
    current_user: Annotated[Member, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> SuccessResponse[LikeToggleResult]:
    movie = get_movie_or_none(db, movie_id)
    if movie is None:
        raise MovieNotFoundError(movie_id)
    ensure_same_family(current_user, movie.family_id)

    existing = db.query(Like).filter(Like.movie_id == movie_id, Like.member_id == current_user.id).first()
    is_liked = existing is None
    if existing is None:
        db.add(Like(movie_id=movie_id, member_id=current_user.id))
    else:
        db.delete(existing)
    db.commit()
    like_count = db.query(func.count(Like.member_id)).filter(Like.movie_id == movie_id).scalar() or 0
    return SuccessResponse(data=LikeToggleResult(is_liked=is_liked, like_count=like_count))
