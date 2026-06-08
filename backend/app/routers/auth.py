from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.exceptions import InvalidCredentialsError, TokenInvalidError
from app.models.member import Member
from app.schemas.auth import LoginPayload, LoginRequest, MePayload, RefreshRequest, TokenPair
from app.schemas.common import SuccessResponse
from app.schemas.family import FamilyOut, MemberPublic
from app.services.auth_service import create_token_pair, decode_token, verify_password

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/login", response_model=SuccessResponse[LoginPayload])
def login(payload: LoginRequest, db: Annotated[Session, Depends(get_db)]) -> SuccessResponse[LoginPayload]:
    member = db.query(Member).filter(Member.email == payload.email).first()
    if member is None or not verify_password(payload.password, member.password_hash):
        raise InvalidCredentialsError()

    tokens = create_token_pair(member.id, member.family_id)
    return SuccessResponse(
        data=LoginPayload(
            member=MemberPublic.model_validate(member),
            family=FamilyOut.model_validate(member.family),
            **tokens,
        )
    )


@router.post("/refresh", response_model=SuccessResponse[TokenPair])
def refresh(payload: RefreshRequest, db: Annotated[Session, Depends(get_db)]) -> SuccessResponse[TokenPair]:
    decoded = decode_token(payload.refresh_token, expected_type="refresh")
    member = db.get(Member, int(decoded["sub"]))
    if member is None:
        raise TokenInvalidError()
    return SuccessResponse(data=TokenPair(**create_token_pair(member.id, member.family_id)))


@router.get("/me", response_model=SuccessResponse[MePayload])
def get_me(current_user: Annotated[Member, Depends(get_current_user)]) -> SuccessResponse[MePayload]:
    return SuccessResponse(
        data=MePayload(
            member=MemberPublic.model_validate(current_user),
            family=FamilyOut.model_validate(current_user.family),
        )
    )
