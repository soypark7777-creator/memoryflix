from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models.member import Member
from app.schemas.common import SuccessResponse
from app.schemas.movie import HomeResponse
from app.services.home_service import get_home_response

router = APIRouter(prefix="/api/home", tags=["home"])


@router.get("/sections", response_model=SuccessResponse[HomeResponse])
def get_home_sections(
    current_user: Annotated[Member, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> SuccessResponse[HomeResponse]:
    return SuccessResponse(data=get_home_response(db, current_user))
