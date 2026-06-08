from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session, selectinload

from app.database import get_db
from app.dependencies import get_current_user
from app.models.feedback import Feedback
from app.models.like import Like
from app.models.member import Member
from app.models.movie import Movie
from app.models.movie_view import MovieView
from app.schemas.auth import MePayload
from app.schemas.common import SuccessResponse
from app.schemas.family import FamilyOut, MemberPublic
from app.schemas.member import MemberList, MemberSummary, MemberUpdate
from app.schemas.stats import MemberStats
from app.services.movie_service import to_movie_summary

router = APIRouter(prefix="/api/members", tags=["members"])


@router.get("", response_model=SuccessResponse[MemberList])
def list_members(
    current_user: Annotated[Member, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> SuccessResponse[MemberList]:
    members = db.query(Member).filter(Member.family_id == current_user.family_id).order_by(Member.id).all()
    return SuccessResponse(data=MemberList(items=[MemberSummary.model_validate(member) for member in members]))


@router.get("/me", response_model=SuccessResponse[MePayload])
def get_member_me(current_user: Annotated[Member, Depends(get_current_user)]) -> SuccessResponse[MePayload]:
    return SuccessResponse(
        data=MePayload(
            member=MemberPublic.model_validate(current_user),
            family=FamilyOut.model_validate(current_user.family),
        )
    )


@router.get("/me/stats", response_model=SuccessResponse[MemberStats])
def get_my_stats(
    current_user: Annotated[Member, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> SuccessResponse[MemberStats]:
    total_views = (
        db.query(func.count(MovieView.id))
        .join(Movie)
        .filter(MovieView.member_id == current_user.id, Movie.family_id == current_user.family_id)
        .scalar()
        or 0
    )
    total_likes_given = (
        db.query(func.count(Like.movie_id))
        .join(Movie, Like.movie_id == Movie.id)
        .filter(Like.member_id == current_user.id, Movie.family_id == current_user.family_id)
        .scalar()
        or 0
    )
    total_feedbacks_written = (
        db.query(func.count(Feedback.id))
        .join(Movie)
        .filter(Feedback.member_id == current_user.id, Movie.family_id == current_user.family_id)
        .scalar()
        or 0
    )
    most_viewed_category = (
        db.query(Movie.category, func.count(MovieView.id).label("view_count"))
        .join(MovieView, MovieView.movie_id == Movie.id)
        .filter(
            MovieView.member_id == current_user.id,
            Movie.family_id == current_user.family_id,
            Movie.category.isnot(None),
        )
        .group_by(Movie.category)
        .order_by(func.count(MovieView.id).desc(), Movie.category.asc())
        .first()
    )
    last_view = (
        db.query(MovieView)
        .join(Movie)
        .options(selectinload(MovieView.movie).selectinload(Movie.people), selectinload(MovieView.movie).selectinload(Movie.tags))
        .filter(MovieView.member_id == current_user.id, Movie.family_id == current_user.family_id)
        .order_by(MovieView.viewed_at.desc(), MovieView.id.desc())
        .first()
    )
    return SuccessResponse(
        data=MemberStats(
            most_viewed_category=most_viewed_category[0] if most_viewed_category else None,
            total_views=int(total_views),
            total_likes_given=int(total_likes_given),
            total_feedbacks_written=int(total_feedbacks_written),
            last_viewed_movie=to_movie_summary(db, last_view.movie, current_user.id) if last_view else None,
        )
    )


@router.patch("/me", response_model=SuccessResponse[MemberSummary])
def update_me(
    payload: MemberUpdate,
    current_user: Annotated[Member, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> SuccessResponse[MemberSummary]:
    updates = payload.model_dump(exclude_unset=True)
    for key, value in updates.items():
        setattr(current_user, key, value)
    db.add(current_user)
    db.commit()
    db.refresh(current_user)
    return SuccessResponse(data=MemberSummary.model_validate(current_user))
