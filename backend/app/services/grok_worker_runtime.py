import asyncio

from app.config import settings
from app.database import SessionLocal
from app.models.grok_job import GrokJob, GrokJobStatus
from app.services.grok_mock_worker import run_mock_grok_worker
from app.services.grok_worker_mock import MockGrokWorker
from app.services.grok_worker_real import RealGrokWorker


def get_grok_worker():
    if settings.GROK_WORKER_MODE == "real":
        return RealGrokWorker()
    return MockGrokWorker()


async def run_configured_grok_worker() -> None:
    if settings.GROK_WORKER_MODE == "real":
        await run_real_grok_worker()
        return
    await run_mock_grok_worker()


async def run_real_grok_worker() -> None:
    worker = RealGrokWorker()
    while True:
        db = SessionLocal()
        try:
            job_ids = [
                job.id
                for job in (
                    db.query(GrokJob)
                    .filter(GrokJob.status.in_([GrokJobStatus.pending, GrokJobStatus.processing]))
                    .order_by(GrokJob.created_at.asc(), GrokJob.id.asc())
                    .all()
                )
            ]
        finally:
            db.close()

        for job_id in job_ids:
            await worker.process_job(job_id)
        await asyncio.sleep(settings.MOCK_GROK_WORKER_INTERVAL_SECONDS)
