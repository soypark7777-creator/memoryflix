from datetime import datetime
from enum import StrEnum

from sqlalchemy import DateTime, Enum, Float, ForeignKey, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base


class MediaFileType(StrEnum):
    photo = "photo"
    video = "video"
    audio = "audio"


class MediaFile(Base):
    __tablename__ = "mediafiles"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    family_id: Mapped[int] = mapped_column(ForeignKey("families.id"), nullable=False, index=True)
    uploaded_by: Mapped[int] = mapped_column(ForeignKey("members.id"), nullable=False)
    file_type: Mapped[MediaFileType] = mapped_column(Enum(MediaFileType, native_enum=False), nullable=False)
    url: Mapped[str] = mapped_column(String(500), nullable=False)
    thumbnail_url: Mapped[str | None] = mapped_column(String(500))
    size_bytes: Mapped[int | None] = mapped_column(Integer)
    taken_at: Mapped[datetime | None] = mapped_column(DateTime)
    gps_lat: Mapped[float | None] = mapped_column(Float)
    gps_lon: Mapped[float | None] = mapped_column(Float)
    uploaded_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)

    uploader: Mapped["Member"] = relationship(back_populates="mediafiles")
