from datetime import datetime

from pydantic import BaseModel, Field


class MediaFileOut(BaseModel):
    id: int
    file_type: str
    url: str
    thumbnail_url: str | None = None
    size_bytes: int | None = None
    taken_at: datetime | None = None
    gps_lat: float | None = None
    gps_lon: float | None = None
    uploaded_at: datetime


class MediaFileUpdate(BaseModel):
    taken_at: datetime | None = None
    gps_lat: float | None = None
    gps_lon: float | None = None


class MediaLibrarySummary(BaseModel):
    photo_count: int = 0
    video_count: int = 0
    audio_count: int = 0
    total_size_bytes: int = 0


class BatchUploadFailure(BaseModel):
    filename: str
    error: str


class BatchUploadResult(BaseModel):
    uploaded: list[MediaFileOut] = Field(default_factory=list)
    failed: list[BatchUploadFailure] = Field(default_factory=list)


class MediaLibrary(BaseModel):
    items: list[MediaFileOut]
    page: int
    size: int
    total: int
    has_next: bool
    summary: MediaLibrarySummary


class ChunkUploadInit(BaseModel):
    filename: str
    content_type: str | None = None
    total_size_bytes: int = Field(ge=1)
    total_chunks: int = Field(ge=1)


class ChunkUploadInitResult(BaseModel):
    upload_id: str
    chunk_size: int
    total_chunks: int


class ChunkUploadProgress(BaseModel):
    upload_id: str
    received_chunks: int
    total_chunks: int
    percent: float
    status: str


class ChunkUploadCompleteRequest(BaseModel):
    upload_id: str
