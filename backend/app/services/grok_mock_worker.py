import asyncio
from datetime import datetime

from sqlalchemy.orm import Session

from app.config import settings
from app.database import SessionLocal
from app.models.grok_job import GrokJob, GrokJobStatus
from app.models.movie import Movie
from app.services.grok_worker_base import GrokWorkerBase

MOCK_PROGRESS_STEP = 20
DEFAULT_STUB_VIDEO_URL = "/uploads/family_1/stream-test.mp4"
DEFAULT_STUB_POSTER_URL = None


class MockGrokWorker(GrokWorkerBase):
    async def process_job(self, job_id: int) -> None:
        db = SessionLocal()
        try:
            job = db.get(GrokJob, job_id)
            if job is not None:
                _advance_job(db, job)
                db.commit()
        finally:
            db.close()


def process_mock_grok_jobs_once(db: Session) -> int:
    jobs = (
        db.query(GrokJob)
        .filter(GrokJob.status.in_([GrokJobStatus.pending, GrokJobStatus.processing]))
        .order_by(GrokJob.created_at.asc(), GrokJob.id.asc())
        .all()
    )
    for job in jobs:
        _advance_job(db, job)
    if jobs:
        db.commit()
    return len(jobs)


async def run_mock_grok_worker() -> None:
    while True:
        db = SessionLocal()
        try:
            process_mock_grok_jobs_once(db)
        finally:
            db.close()
        await asyncio.sleep(settings.MOCK_GROK_WORKER_INTERVAL_SECONDS)


def _advance_job(db: Session, job: GrokJob) -> None:
    if job.status == GrokJobStatus.completed:
        return

    if (job.title_hint or "").strip().lower() == "fail":
        job.status = GrokJobStatus.failed
        job.progress_percent = min(job.progress_percent or 0, 99)
        job.current_step = "Mock generation failed"
        job.error_message = "Mock failure requested by title_hint=fail."
        job.completed_at = datetime.utcnow()
        db.add(job)
        return

    job.status = GrokJobStatus.processing
    job.progress_percent = min(100, (job.progress_percent or 0) + MOCK_PROGRESS_STEP)
    job.current_step = _step_message(job.progress_percent)
    job.error_message = None

    if job.progress_percent >= 100:
        movie = Movie(
            family_id=job.family_id,
            title=job.title_hint or "AI Generated Memory",
            description="AI가 만든 가족 영화입니다.",
            poster_url=DEFAULT_STUB_POSTER_URL,
            video_url=DEFAULT_STUB_VIDEO_URL,
            duration_sec=job.duration_target_sec or 240,
            grok_generated=True,
            grok_job_id=job.id,
            created_by=job.member_id,
        )
        db.add(movie)
        db.flush()
        job.result_movie_id = movie.id
        job.status = GrokJobStatus.completed
        job.current_step = "Completed"
        job.completed_at = datetime.utcnow()

    db.add(job)


def _step_message(progress_percent: int) -> str:
    if progress_percent < 40:
        return "Selecting family memories"
    if progress_percent < 60:
        return "Arranging scenes"
    if progress_percent < 80:
        return "Composing the story"
    if progress_percent < 100:
        return "Rendering preview"
    return "Finalizing movie"
