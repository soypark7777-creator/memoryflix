from typing import Annotated
import json
from datetime import datetime
from pathlib import Path
from uuid import uuid4

from fastapi import APIRouter, Depends, File, Form, Query, UploadFile, status
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.exceptions import ApiError
from app.models.mediafile import MediaFile
from app.models.member import Member
from app.schemas.common import SuccessResponse
from app.schemas.mediafile import (
    BatchUploadFailure,
    BatchUploadResult,
    ChunkUploadCompleteRequest,
    ChunkUploadInit,
    ChunkUploadInitResult,
    ChunkUploadProgress,
    MediaFileOut,
    MediaFileUpdate,
    MediaLibrary,
    MediaLibrarySummary,
)
from app.services.storage_service import UPLOAD_ROOT, delete_local_upload_file, save_existing_upload, save_upload

router = APIRouter(prefix="/api/media", tags=["media"])
CHUNK_SIZE = 10 * 1024 * 1024


def _to_media_out(media: MediaFile, size_bytes: int | None = None) -> MediaFileOut:
    return MediaFileOut(
        id=media.id,
        file_type=str(media.file_type.value if hasattr(media.file_type, "value") else media.file_type),
        url=media.url,
        thumbnail_url=media.thumbnail_url,
        size_bytes=size_bytes if size_bytes is not None else media.size_bytes,
        taken_at=media.taken_at,
        gps_lat=media.gps_lat,
        gps_lon=media.gps_lon,
        uploaded_at=media.uploaded_at,
    )


def _create_media_record(db: Session, current_user: Member, stored: dict) -> MediaFile:
    media = MediaFile(
        family_id=current_user.family_id,
        uploaded_by=current_user.id,
        file_type=stored["file_type"],
        url=stored["url"],
        thumbnail_url=stored["thumbnail_url"],
        size_bytes=stored["size_bytes"],
        taken_at=stored["taken_at"],
        gps_lat=stored["gps_lat"],
        gps_lon=stored["gps_lon"],
    )
    db.add(media)
    return media


def _chunk_dir(upload_id: str) -> Path:
    return UPLOAD_ROOT / "tmp" / upload_id


def _read_chunk_meta(upload_id: str) -> dict:
    meta_path = _chunk_dir(upload_id) / "meta.json"
    if not meta_path.exists():
        raise ApiError(404, "JOB_NOT_FOUND")
    return json.loads(meta_path.read_text(encoding="utf-8"))


def _chunk_progress(upload_id: str, meta: dict) -> ChunkUploadProgress:
    upload_dir = _chunk_dir(upload_id)
    received = len(list(upload_dir.glob("chunk_*"))) if upload_dir.exists() else 0
    total = int(meta["total_chunks"])
    percent = round((received / total) * 100, 2) if total else 0
    status_value = "complete" if received >= total else "uploading"
    return ChunkUploadProgress(
        upload_id=upload_id,
        received_chunks=received,
        total_chunks=total,
        percent=percent,
        status=status_value,
    )


@router.post("/upload", response_model=SuccessResponse[MediaFileOut], status_code=status.HTTP_201_CREATED)
def upload_media(
    current_user: Annotated[Member, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
    file: UploadFile = File(...),
) -> SuccessResponse[MediaFileOut]:
    try:
        stored = save_upload(file, current_user.family_id)
    except ValueError as exc:
        code = str(exc)
        status_code = 413 if code == "FILE_TOO_LARGE" else 415
        raise ApiError(status_code, code) from exc

    media = _create_media_record(db, current_user, stored)
    db.commit()
    db.refresh(media)
    return SuccessResponse(data=_to_media_out(media))


@router.post("/batch-upload", response_model=SuccessResponse[BatchUploadResult], status_code=status.HTTP_201_CREATED)
def batch_upload_media(
    current_user: Annotated[Member, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
    files: list[UploadFile] = File(...),
) -> SuccessResponse[BatchUploadResult]:
    uploaded: list[MediaFileOut] = []
    failed: list[BatchUploadFailure] = []
    for file in files[:20]:
        try:
            stored = save_upload(file, current_user.family_id)
            media = _create_media_record(db, current_user, stored)
            db.flush()
            uploaded.append(_to_media_out(media))
        except ValueError as exc:
            failed.append(BatchUploadFailure(filename=file.filename or "upload", error=str(exc)))
    db.commit()
    return SuccessResponse(data=BatchUploadResult(uploaded=uploaded, failed=failed))


@router.get("/library", response_model=SuccessResponse[MediaLibrary])
def get_media_library(
    current_user: Annotated[Member, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
    file_type: str = Query("all"),
    from_date: datetime | None = Query(None),
    to_date: datetime | None = Query(None),
    sort: str = Query("uploaded_at_desc"),
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
) -> SuccessResponse[MediaLibrary]:
    query = db.query(MediaFile).filter(MediaFile.family_id == current_user.family_id)
    if file_type in {"photo", "video", "audio"}:
        query = query.filter(MediaFile.file_type == file_type)
    if from_date is not None:
        query = query.filter(MediaFile.taken_at >= from_date)
    if to_date is not None:
        query = query.filter(MediaFile.taken_at <= to_date)

    summary_rows = (
        query.with_entities(MediaFile.file_type, func.count(MediaFile.id), func.coalesce(func.sum(MediaFile.size_bytes), 0))
        .group_by(MediaFile.file_type)
        .all()
    )
    summary = MediaLibrarySummary()
    for row_file_type, row_count, row_size in summary_rows:
        kind = str(row_file_type.value if hasattr(row_file_type, "value") else row_file_type)
        if kind == "photo":
            summary.photo_count = int(row_count)
        elif kind == "video":
            summary.video_count = int(row_count)
        elif kind == "audio":
            summary.audio_count = int(row_count)
        summary.total_size_bytes += int(row_size or 0)

    total = query.count()
    order_column = MediaFile.taken_at.desc() if sort == "taken_at_desc" else MediaFile.uploaded_at.desc()
    items = query.order_by(order_column, MediaFile.id.desc()).offset((page - 1) * size).limit(size).all()
    return SuccessResponse(
        data=MediaLibrary(
            items=[_to_media_out(item) for item in items],
            page=page,
            size=size,
            total=total,
            has_next=page * size < total,
            summary=summary,
        )
    )


@router.patch("/{media_id}", response_model=SuccessResponse[MediaFileOut])
def update_media_file(
    media_id: int,
    payload: MediaFileUpdate,
    current_user: Annotated[Member, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> SuccessResponse[MediaFileOut]:
    media = db.query(MediaFile).filter(MediaFile.id == media_id).first()
    if media is None:
        raise ApiError(404, "MEDIA_NOT_FOUND", details={"media_id": media_id})
    if media.family_id != current_user.family_id:
        raise ApiError(403, "NOT_YOUR_FAMILY")

    updates = payload.model_dump(exclude_unset=True)
    for key, value in updates.items():
        setattr(media, key, value)
    db.add(media)
    db.commit()
    db.refresh(media)
    return SuccessResponse(data=_to_media_out(media))


@router.delete("/{media_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_media_file(
    media_id: int,
    current_user: Annotated[Member, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> None:
    media = db.query(MediaFile).filter(MediaFile.id == media_id).first()
    if media is None:
        raise ApiError(404, "MEDIA_NOT_FOUND", details={"media_id": media_id})
    if media.family_id != current_user.family_id:
        raise ApiError(403, "NOT_YOUR_FAMILY")

    delete_local_upload_file(media.thumbnail_url)
    delete_local_upload_file(media.url)
    db.delete(media)
    db.commit()


@router.post("/upload/init", response_model=SuccessResponse[ChunkUploadInitResult], status_code=status.HTTP_201_CREATED)
def init_chunk_upload(
    payload: ChunkUploadInit,
    current_user: Annotated[Member, Depends(get_current_user)],
) -> SuccessResponse[ChunkUploadInitResult]:
    upload_id = uuid4().hex
    upload_dir = _chunk_dir(upload_id)
    upload_dir.mkdir(parents=True, exist_ok=True)
    meta = {
        "family_id": current_user.family_id,
        "member_id": current_user.id,
        "filename": payload.filename,
        "content_type": payload.content_type,
        "total_size_bytes": payload.total_size_bytes,
        "total_chunks": payload.total_chunks,
    }
    (upload_dir / "meta.json").write_text(json.dumps(meta), encoding="utf-8")
    return SuccessResponse(data=ChunkUploadInitResult(upload_id=upload_id, chunk_size=CHUNK_SIZE, total_chunks=payload.total_chunks))


@router.post("/upload/chunk", response_model=SuccessResponse[ChunkUploadProgress])
def upload_chunk(
    current_user: Annotated[Member, Depends(get_current_user)],
    upload_id: str = Form(...),
    chunk_index: int = Form(..., ge=0),
    chunk: UploadFile = File(...),
) -> SuccessResponse[ChunkUploadProgress]:
    meta = _read_chunk_meta(upload_id)
    if meta["family_id"] != current_user.family_id or meta["member_id"] != current_user.id:
        raise ApiError(403, "NOT_YOUR_FAMILY")
    if chunk_index >= int(meta["total_chunks"]):
        raise ApiError(422, "VALIDATION_ERROR", details={"chunk_index": chunk_index})

    upload_dir = _chunk_dir(upload_id)
    chunk_path = upload_dir / f"chunk_{chunk_index:06d}"
    with chunk_path.open("wb") as output:
        while True:
            data = chunk.file.read(1024 * 1024)
            if not data:
                break
            output.write(data)
    return SuccessResponse(data=_chunk_progress(upload_id, meta))


@router.get("/upload/status/{upload_id}", response_model=SuccessResponse[ChunkUploadProgress])
def get_chunk_upload_status(
    upload_id: str,
    current_user: Annotated[Member, Depends(get_current_user)],
) -> SuccessResponse[ChunkUploadProgress]:
    meta = _read_chunk_meta(upload_id)
    if meta["family_id"] != current_user.family_id or meta["member_id"] != current_user.id:
        raise ApiError(403, "NOT_YOUR_FAMILY")
    return SuccessResponse(data=_chunk_progress(upload_id, meta))


@router.post("/upload/complete", response_model=SuccessResponse[MediaFileOut], status_code=status.HTTP_201_CREATED)
def complete_chunk_upload(
    payload: ChunkUploadCompleteRequest,
    current_user: Annotated[Member, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> SuccessResponse[MediaFileOut]:
    meta = _read_chunk_meta(payload.upload_id)
    if meta["family_id"] != current_user.family_id or meta["member_id"] != current_user.id:
        raise ApiError(403, "NOT_YOUR_FAMILY")
    progress = _chunk_progress(payload.upload_id, meta)
    if progress.received_chunks < progress.total_chunks:
        raise ApiError(422, "VALIDATION_ERROR", details=progress.model_dump())

    family_dir = UPLOAD_ROOT / f"family_{current_user.family_id}"
    family_dir.mkdir(parents=True, exist_ok=True)
    safe_name = Path(meta["filename"]).name.replace(" ", "_") or "upload.bin"
    final_path = family_dir / f"{uuid4().hex}_{safe_name}"
    upload_dir = _chunk_dir(payload.upload_id)
    with final_path.open("wb") as output:
        for index in range(int(meta["total_chunks"])):
            chunk_path = upload_dir / f"chunk_{index:06d}"
            if not chunk_path.exists():
                raise ApiError(422, "VALIDATION_ERROR", details={"missing_chunk": index})
            with chunk_path.open("rb") as input_file:
                while True:
                    data = input_file.read(1024 * 1024)
                    if not data:
                        break
                    output.write(data)

    try:
        stored = save_existing_upload(final_path, meta["filename"], meta["content_type"], current_user.family_id)
    except ValueError as exc:
        code = str(exc)
        status_code = 413 if code == "FILE_TOO_LARGE" else 415
        raise ApiError(status_code, code) from exc

    media = _create_media_record(db, current_user, stored)
    db.commit()
    db.refresh(media)
    for path in upload_dir.glob("*"):
        path.unlink(missing_ok=True)
    upload_dir.rmdir()
    return SuccessResponse(data=_to_media_out(media))
