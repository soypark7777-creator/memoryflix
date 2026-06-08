from typing import Annotated

from fastapi import APIRouter, Depends, Header, Query, status
from fastapi.responses import RedirectResponse, StreamingResponse
from sqlalchemy import or_
from sqlalchemy.orm import Session, selectinload

from app.database import get_db
from app.dependencies import get_current_user
from app.exceptions import AdminOnlyError, MediaNotFoundError, MovieNotFoundError, TokenInvalidError
from app.models.member import Member
from app.models.movie import Movie
from app.models.movie_view import MovieView
from app.models.tag import Tag
from app.schemas.common import SuccessResponse
from app.schemas.movie import (
    HomeResponse,
    MovieCreate,
    MovieDetail,
    MovieHistoryItem,
    MovieHistoryResponse,
    MovieSearchResponse,
    MovieUpdate,
    RelatedMoviesResponse,
    ResumeOut,
)
from app.services.home_service import get_home_response
from app.services.movie_service import (
    get_family_members_by_ids,
    get_movie_or_none,
    get_or_create_tags,
    to_movie_detail,
    to_movie_summary,
)
from app.services.permission_service import ensure_same_family
from app.services.auth_service import decode_token
from app.services.recommendation_service import get_related_movies
from app.services.storage_service import path_from_public_upload_url

router = APIRouter(prefix="/api/movies", tags=["movies"])


@router.get("/home", response_model=SuccessResponse[HomeResponse])
def get_movies_home(
    current_user: Annotated[Member, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> SuccessResponse[HomeResponse]:
    return SuccessResponse(data=get_home_response(db, current_user))


@router.get("", response_model=SuccessResponse[MovieSearchResponse])
def list_movies(
    current_user: Annotated[Member, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=50),
) -> SuccessResponse[MovieSearchResponse]:
    query = (
        db.query(Movie)
        .options(selectinload(Movie.people), selectinload(Movie.tags))
        .filter(Movie.family_id == current_user.family_id)
    )
    total = query.count()
    movies = query.order_by(Movie.created_at.desc()).offset((page - 1) * size).limit(size).all()
    return SuccessResponse(
        data=MovieSearchResponse(
            items=[to_movie_summary(db, movie, current_user.id) for movie in movies],
            page=page,
            size=size,
            total=total,
            has_next=page * size < total,
        )
    )


@router.get("/search", response_model=SuccessResponse[MovieSearchResponse])
def search_movies(
    current_user: Annotated[Member, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
    q: str = Query("", min_length=0),
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=50),
) -> SuccessResponse[MovieSearchResponse]:
    query = (
        db.query(Movie)
        .options(selectinload(Movie.people), selectinload(Movie.tags))
        .outerjoin(Movie.tags)
        .filter(Movie.family_id == current_user.family_id)
    )
    term = q.strip()
    if term:
        like_term = f"%{term}%"
        query = query.filter(
            or_(
                Movie.title.ilike(like_term),
                Movie.description.ilike(like_term),
                Movie.location.ilike(like_term),
                Tag.name.ilike(like_term),
            )
        )
    query = query.distinct()
    total = query.count()
    movies = query.order_by(Movie.created_at.desc()).offset((page - 1) * size).limit(size).all()
    return SuccessResponse(
        data=MovieSearchResponse(
            items=[to_movie_summary(db, movie, current_user.id) for movie in movies],
            page=page,
            size=size,
            total=total,
            has_next=page * size < total,
        )
    )


@router.get("/history", response_model=SuccessResponse[MovieHistoryResponse])
def get_movie_history(
    current_user: Annotated[Member, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
    page: int = Query(1, ge=1),
    size: int = Query(8, ge=1, le=50),
) -> SuccessResponse[MovieHistoryResponse]:
    rows = (
        db.query(MovieView)
        .join(Movie)
        .options(selectinload(MovieView.movie).selectinload(Movie.people), selectinload(MovieView.movie).selectinload(Movie.tags))
        .filter(MovieView.member_id == current_user.id, Movie.family_id == current_user.family_id)
        .order_by(MovieView.viewed_at.desc(), MovieView.id.desc())
        .all()
    )

    latest_by_movie: list[MovieView] = []
    seen_movie_ids: set[int] = set()
    for view in rows:
        if view.movie_id in seen_movie_ids:
            continue
        seen_movie_ids.add(view.movie_id)
        latest_by_movie.append(view)

    total = len(latest_by_movie)
    start = (page - 1) * size
    page_rows = latest_by_movie[start : start + size]
    return SuccessResponse(
        data=MovieHistoryResponse(
            items=[
                MovieHistoryItem(
                    movie=to_movie_summary(db, view.movie, current_user.id),
                    progress_sec=view.watched_seconds,
                    watched_at=view.viewed_at,
                )
                for view in page_rows
            ],
            page=page,
            size=size,
            total=total,
            has_next=page * size < total,
        )
    )


@router.get("/{movie_id}", response_model=SuccessResponse[MovieDetail])
def get_movie(
    movie_id: int,
    current_user: Annotated[Member, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> SuccessResponse[MovieDetail]:
    movie = get_movie_or_none(db, movie_id)
    if movie is None:
        raise MovieNotFoundError(movie_id)
    ensure_same_family(current_user, movie.family_id)
    return SuccessResponse(data=to_movie_detail(db, movie, current_user.id))


@router.get("/{movie_id}/related", response_model=SuccessResponse[RelatedMoviesResponse])
def get_related_movie_items(
    movie_id: int,
    current_user: Annotated[Member, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> SuccessResponse[RelatedMoviesResponse]:
    movie = get_movie_or_none(db, movie_id)
    if movie is None:
        raise MovieNotFoundError(movie_id)
    ensure_same_family(current_user, movie.family_id)
    related = get_related_movies(db, movie, limit=4)
    return SuccessResponse(
        data=RelatedMoviesResponse(items=[to_movie_summary(db, item, current_user.id) for item in related])
    )


@router.get("/{movie_id}/resume", response_model=SuccessResponse[ResumeOut])
def get_movie_resume(
    movie_id: int,
    current_user: Annotated[Member, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> SuccessResponse[ResumeOut]:
    movie = get_movie_or_none(db, movie_id)
    if movie is None:
        raise MovieNotFoundError(movie_id)
    ensure_same_family(current_user, movie.family_id)
    view = (
        db.query(MovieView)
        .filter(MovieView.movie_id == movie_id, MovieView.member_id == current_user.id)
        .order_by(MovieView.viewed_at.desc(), MovieView.id.desc())
        .first()
    )
    if view is None:
        return SuccessResponse(data=ResumeOut(movie_id=movie_id))
    return SuccessResponse(
        data=ResumeOut(
            movie_id=movie_id,
            watched_seconds=view.watched_seconds,
            completed=view.completed,
            viewed_at=view.viewed_at,
        )
    )


@router.get("/{movie_id}/stream")
def stream_movie(
    movie_id: int,
    db: Annotated[Session, Depends(get_db)],
    range_header: Annotated[str | None, Header(alias="Range")] = None,
    authorization: Annotated[str | None, Header(alias="Authorization")] = None,
    token: str | None = Query(None),
):
    current_user = _current_user_from_stream_token(db, authorization, token)
    movie = get_movie_or_none(db, movie_id)
    if movie is None:
        raise MovieNotFoundError(movie_id)
    ensure_same_family(current_user, movie.family_id)
    path = path_from_public_upload_url(movie.video_url)
    if path is None:
        if movie.video_url and movie.video_url.startswith(("http://", "https://")):
            return RedirectResponse(movie.video_url)
        raise MediaNotFoundError(movie_id)
    if not path.exists() or not path.is_file():
        raise MediaNotFoundError(movie_id)

    file_size = path.stat().st_size
    start = 0
    end = file_size - 1
    status_code = status.HTTP_200_OK
    headers = {"Accept-Ranges": "bytes", "Content-Type": "video/mp4"}

    if range_header and range_header.startswith("bytes="):
        status_code = status.HTTP_206_PARTIAL_CONTENT
        range_value = range_header.replace("bytes=", "", 1)
        start_text, _, end_text = range_value.partition("-")
        start = int(start_text) if start_text else 0
        end = int(end_text) if end_text else file_size - 1
        end = min(end, file_size - 1)
        headers["Content-Range"] = f"bytes {start}-{end}/{file_size}"
        headers["Content-Length"] = str(end - start + 1)
    else:
        headers["Content-Length"] = str(file_size)

    def iter_file():
        with path.open("rb") as file:
            file.seek(start)
            remaining = end - start + 1
            while remaining > 0:
                chunk = file.read(min(1024 * 1024, remaining))
                if not chunk:
                    break
                remaining -= len(chunk)
                yield chunk

    return StreamingResponse(iter_file(), status_code=status_code, headers=headers)


def _current_user_from_stream_token(db: Session, authorization: str | None, query_token: str | None) -> Member:
    raw_token = query_token
    if authorization and authorization.lower().startswith("bearer "):
        raw_token = authorization.split(" ", 1)[1]
    if not raw_token:
        raise TokenInvalidError()
    payload = decode_token(raw_token, expected_type="access")
    member = db.get(Member, int(payload["sub"]))
    if member is None:
        raise TokenInvalidError()
    return member


@router.post("", response_model=SuccessResponse[MovieDetail], status_code=status.HTTP_201_CREATED)
def create_movie(
    payload: MovieCreate,
    current_user: Annotated[Member, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> SuccessResponse[MovieDetail]:
    movie = Movie(
        family_id=current_user.family_id,
        title=payload.title,
        description=payload.description,
        video_url=payload.video_url,
        poster_url=payload.poster_url,
        duration_sec=payload.duration_sec,
        event_date=payload.event_date,
        location=payload.location,
        category=payload.category,
        created_by=current_user.id,
    )
    movie.people = get_family_members_by_ids(db, current_user.family_id, payload.people_ids)
    movie.tags = get_or_create_tags(db, current_user.family_id, payload.tags)
    db.add(movie)
    db.commit()
    db.refresh(movie)
    movie = get_movie_or_none(db, movie.id)
    return SuccessResponse(data=to_movie_detail(db, movie, current_user.id))


@router.patch("/{movie_id}", response_model=SuccessResponse[MovieDetail])
def update_movie(
    movie_id: int,
    payload: MovieUpdate,
    current_user: Annotated[Member, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> SuccessResponse[MovieDetail]:
    movie = get_movie_or_none(db, movie_id)
    if movie is None:
        raise MovieNotFoundError(movie_id)
    ensure_same_family(current_user, movie.family_id)

    updates = payload.model_dump(exclude_unset=True, exclude={"tags", "people_ids"})
    for key, value in updates.items():
        setattr(movie, key, value)
    if payload.people_ids is not None:
        movie.people = get_family_members_by_ids(db, current_user.family_id, payload.people_ids)
    if payload.tags is not None:
        movie.tags = get_or_create_tags(db, current_user.family_id, payload.tags)
    db.add(movie)
    db.commit()
    movie = get_movie_or_none(db, movie_id)
    return SuccessResponse(data=to_movie_detail(db, movie, current_user.id))


@router.delete("/{movie_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_movie(
    movie_id: int,
    current_user: Annotated[Member, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> None:
    movie = (
        db.query(Movie)
        .options(selectinload(Movie.people), selectinload(Movie.tags))
        .filter(Movie.id == movie_id)
        .first()
    )
    if movie is None:
        raise MovieNotFoundError(movie_id)
    ensure_same_family(current_user, movie.family_id)
    if not current_user.is_admin:
        raise AdminOnlyError()
    db.delete(movie)
    db.commit()
