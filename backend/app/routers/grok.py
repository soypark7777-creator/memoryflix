from datetime import datetime
from typing import Annotated

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.exceptions import AdminOnlyError, ApiError, NotYourFamilyError
from app.models.grok_job import GrokJob, GrokJobStatus
from app.models.mediafile import MediaFile, MediaFileType
from app.models.member import Member
from app.schemas.common import SuccessResponse
from app.schemas.grok import GrokGenerateRequest, GrokJobCreateOut, GrokJobList, GrokJobOut, GrokJobStatusUpdate

router = APIRouter(prefix="/api/grok", tags=["grok"])


def _to_job_out(job: GrokJob) -> GrokJobOut:
    return GrokJobOut(
        job_id=job.id,
        title_hint=job.title_hint,
        status=job.status,
        progress_percent=job.progress_percent,
        current_step=job.current_step,
        estimated_seconds=job.estimated_seconds,
        estimated_remaining_seconds=_estimate_remaining(job),
        result_movie_id=job.result_movie_id,
        error_message=job.error_message,
        created_at=job.created_at,
        completed_at=job.completed_at,
    )


def _estimate_remaining(job: GrokJob) -> int | None:
    if not job.estimated_seconds or job.progress_percent <= 0 or job.status not in {
        GrokJobStatus.pending,
        GrokJobStatus.processing,
    }:
        return None
    remaining_ratio = max(0, 100 - job.progress_percent) / 100
    return int(job.estimated_seconds * remaining_ratio)


def _get_job_for_family(db: Session, job_id: int, family_id: int) -> GrokJob:
    job = db.query(GrokJob).filter(GrokJob.id == job_id).first()
    if job is None:
        raise ApiError(404, "JOB_NOT_FOUND")
    if job.family_id != family_id:
        raise NotYourFamilyError()
    return job


@router.post("/generate", response_model=SuccessResponse[GrokJobCreateOut], status_code=status.HTTP_202_ACCEPTED)
def generate_movie(
    payload: GrokGenerateRequest,
    current_user: Annotated[Member, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> SuccessResponse[GrokJobCreateOut]:
    unique_media_ids = list(dict.fromkeys(payload.media_ids))
    media_items = (
        db.query(MediaFile)
        .filter(MediaFile.id.in_(unique_media_ids), MediaFile.family_id == current_user.family_id)
        .all()
    )
    visual_media_items = [
        media for media in media_items
        if str(media.file_type.value if hasattr(media.file_type, "value") else media.file_type) in {"photo", "video"}
    ]
    has_video = any(
        str(media.file_type.value if hasattr(media.file_type, "value") else media.file_type) == MediaFileType.video.value
        for media in visual_media_items
    )
    if not has_video and len(visual_media_items) < 3:
        raise ApiError(400, "NOT_ENOUGH_MEDIA")

    job = GrokJob(
        family_id=current_user.family_id,
        member_id=current_user.id,
        status=GrokJobStatus.pending,
        source_files=[media.id for media in visual_media_items],
        prompt=payload.additional_prompt,
        title_hint=payload.title_hint,
        mood=payload.mood,
        duration_target_sec=payload.duration_target_sec,
        include_music=payload.include_music,
        additional_prompt=payload.additional_prompt,
        progress_percent=0,
        current_step="Waiting to start",
        estimated_seconds=180,
    )
    db.add(job)
    db.commit()
    db.refresh(job)
    return SuccessResponse(
        data=GrokJobCreateOut(job_id=job.id, status=job.status, estimated_seconds=job.estimated_seconds, created_at=job.created_at)
    )


@router.get("/jobs/{job_id}", response_model=SuccessResponse[GrokJobOut])
def get_job_status(
    job_id: int,
    current_user: Annotated[Member, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> SuccessResponse[GrokJobOut]:
    job = _get_job_for_family(db, job_id, current_user.family_id)
    return SuccessResponse(data=_to_job_out(job))


@router.get("/jobs", response_model=SuccessResponse[GrokJobList])
def list_my_jobs(
    current_user: Annotated[Member, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=50),
) -> SuccessResponse[GrokJobList]:
    query = db.query(GrokJob).filter(GrokJob.family_id == current_user.family_id)
    total = query.count()
    jobs = query.order_by(GrokJob.created_at.desc(), GrokJob.id.desc()).offset((page - 1) * size).limit(size).all()
    return SuccessResponse(
        data=GrokJobList(
            items=[_to_job_out(job) for job in jobs],
            page=page,
            size=size,
            total=total,
            has_next=page * size < total,
        )
    )


@router.patch("/jobs/{job_id}/status", response_model=SuccessResponse[GrokJobOut])
def update_job_status(
    job_id: int,
    payload: GrokJobStatusUpdate,
    current_user: Annotated[Member, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> SuccessResponse[GrokJobOut]:
    if not current_user.is_admin:
        raise AdminOnlyError()
    job = _get_job_for_family(db, job_id, current_user.family_id)
    job.status = payload.status
    if payload.progress_percent is not None:
        job.progress_percent = payload.progress_percent
    if payload.current_step is not None:
        job.current_step = payload.current_step
    if payload.estimated_seconds is not None:
        job.estimated_seconds = payload.estimated_seconds
    if payload.result_movie_id is not None:
        job.result_movie_id = payload.result_movie_id
    job.error_message = payload.error_message
    if payload.status in {GrokJobStatus.completed, GrokJobStatus.failed}:
        job.completed_at = datetime.utcnow()
        job.progress_percent = 100 if payload.status == GrokJobStatus.completed else job.progress_percent
    db.add(job)
    db.commit()
    db.refresh(job)
    return SuccessResponse(data=_to_job_out(job))
