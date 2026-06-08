from sqlalchemy import func
from sqlalchemy.orm import Session, selectinload

from app.models.feedback import Feedback
from app.models.like import Like
from app.models.member import Member
from app.models.movie import Movie
from app.models.movie_view import MovieView
from app.models.tag import Tag
from app.schemas.member import MemberSummary
from app.schemas.movie import MovieDetail, MovieStats, MovieSummary
from app.services.recommendation_service import get_related_movies


def get_movie_or_none(db: Session, movie_id: int) -> Movie | None:
    return (
        db.query(Movie)
        .options(selectinload(Movie.people), selectinload(Movie.tags), selectinload(Movie.creator))
        .filter(Movie.id == movie_id)
        .first()
    )


def get_or_create_tags(db: Session, family_id: int, tag_names: list[str]) -> list[Tag]:
    tags: list[Tag] = []
    for raw_name in tag_names:
        name = raw_name.strip()
        if not name:
            continue
        tag = db.query(Tag).filter(Tag.family_id == family_id, Tag.name == name).first()
        if tag is None:
            tag = Tag(family_id=family_id, name=name)
            db.add(tag)
            db.flush()
        tags.append(tag)
    return tags


def get_family_members_by_ids(db: Session, family_id: int, member_ids: list[int]) -> list[Member]:
    if not member_ids:
        return []
    return db.query(Member).filter(Member.family_id == family_id, Member.id.in_(member_ids)).all()


def movie_counts(db: Session, movie_id: int, member_id: int) -> MovieStats:
    like_count = db.query(func.count(Like.member_id)).filter(Like.movie_id == movie_id).scalar() or 0
    feedback_count = db.query(func.count(Feedback.id)).filter(Feedback.movie_id == movie_id).scalar() or 0
    view_count = db.query(func.count(MovieView.id)).filter(MovieView.movie_id == movie_id).scalar() or 0
    is_liked = (
        db.query(Like).filter(Like.movie_id == movie_id, Like.member_id == member_id).first() is not None
    )
    return MovieStats(
        like_count=like_count,
        feedback_count=feedback_count,
        view_count=view_count,
        is_liked_by_me=is_liked,
    )


def to_movie_summary(db: Session, movie: Movie, member_id: int) -> MovieSummary:
    stats = movie_counts(db, movie.id, member_id)
    return MovieSummary(
        id=movie.id,
        title=movie.title,
        poster_url=movie.poster_url,
        duration_sec=movie.duration_sec,
        event_date=movie.event_date,
        category=movie.category,
        people=[MemberSummary.model_validate(member) for member in movie.people],
        like_count=stats.like_count,
        feedback_count=stats.feedback_count,
        is_liked_by_me=stats.is_liked_by_me,
        created_at=movie.created_at,
    )


def to_movie_summary_with_progress(db: Session, movie: Movie, member_id: int, progress_sec: int) -> MovieSummary:
    summary = to_movie_summary(db, movie, member_id)
    summary.progress_sec = progress_sec
    return summary


def to_movie_detail(db: Session, movie: Movie, member_id: int) -> MovieDetail:
    related = get_related_movies(db, movie)
    return MovieDetail(
        id=movie.id,
        title=movie.title,
        description=movie.description,
        poster_url=movie.poster_url,
        video_url=movie.video_url,
        duration_sec=movie.duration_sec,
        event_date=movie.event_date,
        location=movie.location,
        category=movie.category,
        tags=[tag.name for tag in movie.tags],
        people=[MemberSummary.model_validate(member) for member in movie.people],
        grok_generated=movie.grok_generated,
        created_by=MemberSummary.model_validate(movie.creator) if movie.creator else None,
        created_at=movie.created_at,
        stats=movie_counts(db, movie.id, member_id),
        related_movies=[to_movie_summary(db, item, member_id) for item in related],
    )
