from datetime import date, datetime

from sqlalchemy import Boolean, Column, Date, DateTime, ForeignKey, Integer, String, Table, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base


movie_people = Table(
    "movie_people",
    Base.metadata,
    Column("movie_id", ForeignKey("movies.id"), primary_key=True),
    Column("member_id", ForeignKey("members.id"), primary_key=True),
)


class Movie(Base):
    __tablename__ = "movies"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    family_id: Mapped[int] = mapped_column(ForeignKey("families.id"), nullable=False, index=True)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str | None] = mapped_column(Text)
    video_url: Mapped[str | None] = mapped_column(String(500))
    poster_url: Mapped[str | None] = mapped_column(String(500))
    duration_sec: Mapped[int | None] = mapped_column(Integer)
    event_date: Mapped[date | None] = mapped_column(Date)
    location: Mapped[str | None] = mapped_column(String(200))
    category: Mapped[str | None] = mapped_column(String(50))
    grok_generated: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    grok_job_id: Mapped[int | None] = mapped_column(Integer, nullable=True, index=True)
    created_by: Mapped[int | None] = mapped_column(ForeignKey("members.id"))
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)

    family: Mapped["Family"] = relationship(back_populates="movies")
    creator: Mapped["Member | None"] = relationship(back_populates="created_movies")
    people: Mapped[list["Member"]] = relationship(secondary=movie_people)
    tags: Mapped[list["Tag"]] = relationship(secondary="movie_tags", back_populates="movies")
    feedbacks: Mapped[list["Feedback"]] = relationship(back_populates="movie")
    views: Mapped[list["MovieView"]] = relationship(back_populates="movie")
