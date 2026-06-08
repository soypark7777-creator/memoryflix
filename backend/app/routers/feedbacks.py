from typing import Annotated
from pathlib import Path
import subprocess
from uuid import uuid4

from fastapi import APIRouter, Depends, File, UploadFile, status
from sqlalchemy.orm import Session, selectinload

from app.database import get_db
from app.dependencies import get_current_user
from app.exceptions import (
    AudioTooLargeError,
    EmptyContentError,
    MovieNotFoundError,
    NotYourFeedbackError,
    UnsupportedAudioFormatError,
)
from app.models.feedback import Feedback
from app.models.member import Member
from app.models.movie import Movie
from app.schemas.common import SuccessResponse
from app.schemas.feedback import FeedbackCreate, FeedbackList, FeedbackOut, FamilyFeedbackList, FamilyFeedbackOut
from app.schemas.member import MemberSummary
from app.services.movie_service import get_movie_or_none, to_movie_summary
from app.services.permission_service import ensure_same_family
from app.services.storage_service import UPLOAD_ROOT

router = APIRouter(tags=["feedbacks"])
ALLOWED_AUDIO_EXTENSIONS = {"webm", "mp3", "m4a", "ogg"}
MAX_AUDIO_BYTES = 10 * 1024 * 1024


def _to_feedback_out(feedback: Feedback) -> FeedbackOut:
    return FeedbackOut(
        id=feedback.id,
        content=feedback.content,
        audio_url=feedback.audio_url,
        member=MemberSummary.model_validate(feedback.member),
        created_at=feedback.created_at,
    )


def _save_audio_file(audio: UploadFile, family_id: int, content: bytes) -> tuple[str, Path]:
    extension = Path(audio.filename or "").suffix.lower().lstrip(".")
    if extension not in ALLOWED_AUDIO_EXTENSIONS:
        raise UnsupportedAudioFormatError()
    if len(content) > MAX_AUDIO_BYTES:
        raise AudioTooLargeError()

    audio_dir = UPLOAD_ROOT / f"family_{family_id}" / "audio"
    audio_dir.mkdir(parents=True, exist_ok=True)
    filename = f"{uuid4().hex}.{extension}"
    path = audio_dir / filename
    path.write_bytes(content)
    return f"/uploads/family_{family_id}/audio/{filename}", path


def _probe_audio_duration(path: Path) -> int | None:
    try:
        result = subprocess.run(
            [
                "ffprobe",
                "-v",
                "quiet",
                "-show_entries",
                "format=duration",
                "-of",
                "csv=p=0",
                str(path),
            ],
            check=True,
            capture_output=True,
            text=True,
            timeout=10,
        )
        value = float(result.stdout.strip())
    except (ValueError, subprocess.SubprocessError, FileNotFoundError):
        return None
    return max(0, round(value))


@router.get("/api/movies/{movie_id}/feedbacks", response_model=SuccessResponse[FeedbackList])
def list_movie_feedbacks(
    movie_id: int,
    current_user: Annotated[Member, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> SuccessResponse[FeedbackList]:
    movie = get_movie_or_none(db, movie_id)
    if movie is None:
        raise MovieNotFoundError(movie_id)
    ensure_same_family(current_user, movie.family_id)

    feedbacks = (
        db.query(Feedback)
        .options(selectinload(Feedback.member))
        .filter(Feedback.movie_id == movie_id)
        .order_by(Feedback.created_at.asc(), Feedback.id.asc())
        .all()
    )
    return SuccessResponse(data=FeedbackList(items=[_to_feedback_out(feedback) for feedback in feedbacks]))


@router.post(
    "/api/movies/{movie_id}/feedbacks",
    response_model=SuccessResponse[FeedbackOut],
    status_code=status.HTTP_201_CREATED,
)
def create_movie_feedback(
    movie_id: int,
    payload: FeedbackCreate,
    current_user: Annotated[Member, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> SuccessResponse[FeedbackOut]:
    movie = get_movie_or_none(db, movie_id)
    if movie is None:
        raise MovieNotFoundError(movie_id)
    ensure_same_family(current_user, movie.family_id)

    content = payload.content.strip() if payload.content else None
    audio_url = payload.audio_url.strip() if payload.audio_url else None
    if not content and not audio_url:
        raise EmptyContentError()

    feedback = Feedback(movie_id=movie_id, member_id=current_user.id, content=content, audio_url=audio_url)
    db.add(feedback)
    db.commit()
    db.refresh(feedback)
    feedback = (
        db.query(Feedback)
        .options(selectinload(Feedback.member))
        .filter(Feedback.id == feedback.id)
        .one()
    )
    return SuccessResponse(data=_to_feedback_out(feedback))


@router.post(
    "/api/movies/{movie_id}/feedbacks/audio",
    response_model=SuccessResponse[dict[str, str]],
    status_code=status.HTTP_201_CREATED,
)
async def upload_feedback_audio(
    movie_id: int,
    current_user: Annotated[Member, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
    audio: UploadFile = File(...),
) -> SuccessResponse[dict[str, str]]:
    movie = get_movie_or_none(db, movie_id)
    if movie is None:
        raise MovieNotFoundError(movie_id)
    ensure_same_family(current_user, movie.family_id)

    content = await audio.read()
    audio_url, _ = _save_audio_file(audio, current_user.family_id, content)

    return SuccessResponse(data={"audio_url": audio_url})


@router.post(
    "/api/media/upload/audio",
    response_model=SuccessResponse[dict[str, str | int | None]],
    status_code=status.HTTP_201_CREATED,
)
async def upload_media_audio(
    current_user: Annotated[Member, Depends(get_current_user)],
    file: UploadFile = File(...),
) -> SuccessResponse[dict[str, str | int | None]]:
    content = await file.read()
    audio_url, path = _save_audio_file(file, current_user.family_id, content)
    return SuccessResponse(data={"audio_url": audio_url, "duration_sec": _probe_audio_duration(path)})


@router.get("/api/feedbacks/family", response_model=SuccessResponse[FamilyFeedbackList])
def list_family_feedbacks(
    current_user: Annotated[Member, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
    page: int = 1,
    size: int = 20,
) -> SuccessResponse[FamilyFeedbackList]:
    page = max(page, 1)
    size = min(max(size, 1), 50)
    query = (
        db.query(Feedback)
        .options(selectinload(Feedback.member), selectinload(Feedback.movie))
        .join(Feedback.movie)
        .filter(Movie.family_id == current_user.family_id)
    )
    total = query.count()
    feedbacks = query.order_by(Feedback.created_at.desc()).offset((page - 1) * size).limit(size).all()
    items = [
        FamilyFeedbackOut(
            id=feedback.id,
            content=feedback.content,
            audio_url=feedback.audio_url,
            member=MemberSummary.model_validate(feedback.member),
            created_at=feedback.created_at,
            movie=to_movie_summary(db, feedback.movie, current_user.id),
        )
        for feedback in feedbacks
    ]
    return SuccessResponse(
        data=FamilyFeedbackList(items=items, page=page, size=size, total=total, has_next=page * size < total)
    )


@router.delete("/api/feedbacks/{feedback_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_feedback(
    feedback_id: int,
    current_user: Annotated[Member, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> None:
    feedback = (
        db.query(Feedback)
        .options(selectinload(Feedback.movie))
        .filter(Feedback.id == feedback_id)
        .first()
    )
    if feedback is None:
        raise NotYourFeedbackError()
    ensure_same_family(current_user, feedback.movie.family_id)
    if feedback.member_id != current_user.id and not current_user.is_admin:
        raise NotYourFeedbackError()

    db.delete(feedback)
    db.commit()
