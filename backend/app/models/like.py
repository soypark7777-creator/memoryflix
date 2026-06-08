from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, func
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class Like(Base):
    __tablename__ = "likes"

    movie_id: Mapped[int] = mapped_column(ForeignKey("movies.id"), primary_key=True)
    member_id: Mapped[int] = mapped_column(ForeignKey("members.id"), primary_key=True)
    liked_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)
