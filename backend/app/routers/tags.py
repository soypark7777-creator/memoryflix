from typing import Annotated

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models.member import Member
from app.models.tag import Tag, movie_tags
from app.schemas.common import SuccessResponse
from app.schemas.movie import TagOut

router = APIRouter(prefix="/api/tags", tags=["tags"])


class TagList(BaseModel):
    items: list[TagOut]


@router.get("", response_model=SuccessResponse[TagList])
def list_tags(
    current_user: Annotated[Member, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> SuccessResponse[TagList]:
    rows = (
        db.query(Tag, func.count(movie_tags.c.movie_id).label("movie_count"))
        .outerjoin(movie_tags, Tag.id == movie_tags.c.tag_id)
        .filter(Tag.family_id == current_user.family_id)
        .group_by(Tag.id)
        .order_by(Tag.name)
        .all()
    )
    return SuccessResponse(data=TagList(items=[TagOut(id=tag.id, name=tag.name, movie_count=count) for tag, count in rows]))
