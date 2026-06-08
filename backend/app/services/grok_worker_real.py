from datetime import datetime
from pathlib import Path

from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.models.grok_job import GrokJob, GrokJobStatus
from app.models.mediafile import MediaFile
from app.models.movie import Movie
from app.services.ffmpeg_service import FFmpegService
from app.services.grok_worker_base import GrokWorkerBase
from app.services.storage_service import UPLOAD_ROOT, path_from_public_upload_url


class RealGrokWorker(GrokWorkerBase):
    """Local production pipeline that composes selected media into an mp4."""

    def __init__(self, ffmpeg_service: FFmpegService | None = None):
        self.ffmpeg_service = ffmpeg_service or FFmpegService()

    async def process_job(self, job_id: int) -> None:
        db = SessionLocal()
        try:
            job = db.get(GrokJob, job_id)
            if job is not None:
                await process_real_grok_job(db, job, self.ffmpeg_service)
        finally:
            db.close()


async def process_real_grok_job(
    db: Session,
    job: GrokJob,
    ffmpeg_service: FFmpegService | None = None,
) -> None:
    if job.status == GrokJobStatus.completed:
        return
    if (job.title_hint or "").strip().lower() == "fail":
        _fail_job(db, job, "Real generation failed by title_hint=fail.")
        return

    ffmpeg_service = ffmpeg_service or FFmpegService()
    job.status = GrokJobStatus.processing
    job.progress_percent = max(job.progress_percent or 0, 10)
    job.current_step = "Loading selected family memories"
    job.error_message = None
    db.add(job)
    db.commit()
    db.refresh(job)

    media_items = _load_source_media(db, job)
    local_paths = [path for path in (path_from_public_upload_url(media.url) for media in media_items) if path is not None]
    local_paths = [path for path in local_paths if path.exists() and path.is_file()]
    if not local_paths:
        _fail_job(db, job, "No local media files are available for this job.")
        return

    job.progress_percent = 35
    job.current_step = "Composing movie with FFmpeg"
    db.add(job)
    db.commit()
    db.refresh(job)

    output_path = _output_path_for(job)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    try:
        await ffmpeg_service.compose_movie(
            media_paths=[str(path) for path in local_paths],
            output_path=str(output_path),
            duration_sec=job.duration_target_sec or 240,
            include_music=job.include_music,
        )
    except Exception as exc:
        _fail_job(db, job, f"FFmpeg composition failed: {exc}")
        return

    job.progress_percent = 85
    job.current_step = "Saving generated movie"
    db.add(job)
    db.commit()
    db.refresh(job)

    first_media = media_items[0] if media_items else None
    movie = Movie(
        family_id=job.family_id,
        title=job.title_hint or "AI Generated Family Movie",
        description=_description_for(job),
        poster_url=first_media.thumbnail_url if first_media else None,
        video_url=_public_upload_url(output_path),
        duration_sec=job.duration_target_sec or 240,
        category="grok",
        grok_generated=True,
        grok_job_id=job.id,
        created_by=job.member_id,
    )
    db.add(movie)
    db.flush()

    job.result_movie_id = movie.id
    job.status = GrokJobStatus.completed
    job.progress_percent = 100
    job.current_step = "Completed"
    job.completed_at = datetime.utcnow()
    db.add(job)
    db.commit()


def _load_source_media(db: Session, job: GrokJob) -> list[MediaFile]:
    media_ids = list(dict.fromkeys(job.source_files or []))
    if not media_ids:
        return []
    return (
        db.query(MediaFile)
        .filter(MediaFile.id.in_(media_ids), MediaFile.family_id == job.family_id)
        .filter(MediaFile.file_type.in_(["photo", "video"]))
        .order_by(MediaFile.uploaded_at.asc(), MediaFile.id.asc())
        .all()
    )


def _output_path_for(job: GrokJob) -> Path:
    return UPLOAD_ROOT / f"family_{job.family_id}" / "generated" / f"grok_job_{job.id}.mp4"


def _public_upload_url(path: Path) -> str:
    relative = path.resolve().relative_to(UPLOAD_ROOT.resolve()).as_posix()
    return f"/uploads/{relative}"


def _description_for(job: GrokJob) -> str:
    mood = job.mood or "warm"
    prompt = f" {job.additional_prompt.strip()}" if job.additional_prompt else ""
    return f"AI가 만든 가족 영화입니다. 분위기: {mood}.{prompt}"


def _fail_job(db: Session, job: GrokJob, message: str) -> None:
    job.status = GrokJobStatus.failed
    job.progress_percent = min(job.progress_percent or 0, 99)
    job.current_step = "Failed"
    job.error_message = message
    job.completed_at = datetime.utcnow()
    db.add(job)
    db.commit()
