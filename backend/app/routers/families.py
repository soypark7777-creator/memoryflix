from typing import Annotated

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.exceptions import EmailAlreadyExistsError, InvalidInviteCodeError
from app.models.family import Family
from app.models.member import Member
from app.schemas.common import SuccessResponse
from app.schemas.family import AuthPayload, FamilyCreateRequest, FamilyJoinRequest, FamilyOut, MemberPublic
from app.services.auth_service import create_token_pair, hash_password
from app.services.family_service import create_family_with_unique_invite_code

router = APIRouter(prefix="/api/families", tags=["families"])


def _email_exists(db: Session, email: str) -> bool:
    return db.query(Member).filter(Member.email == email).first() is not None


@router.post("/create", response_model=SuccessResponse[AuthPayload], status_code=status.HTTP_201_CREATED)
def create_family(payload: FamilyCreateRequest, db: Annotated[Session, Depends(get_db)]) -> SuccessResponse[AuthPayload]:
    if _email_exists(db, payload.admin_email):
        raise EmailAlreadyExistsError(payload.admin_email)

    family = create_family_with_unique_invite_code(db, payload.family_name)
    db.add(family)
    db.flush()

    member = Member(
        family_id=family.id,
        email=payload.admin_email,
        password_hash=hash_password(payload.admin_password),
        display_name=payload.admin_display_name,
        role=payload.admin_role,
        is_admin=True,
        large_text_mode=False,
    )
    db.add(member)
    db.commit()
    db.refresh(family)
    db.refresh(member)

    tokens = create_token_pair(member.id, family.id)
    return SuccessResponse(
        data=AuthPayload(
            family=FamilyOut.model_validate(family),
            member=MemberPublic.model_validate(member),
            **tokens,
        )
    )


@router.post("/join", response_model=SuccessResponse[AuthPayload], status_code=status.HTTP_201_CREATED)
def join_family(payload: FamilyJoinRequest, db: Annotated[Session, Depends(get_db)]) -> SuccessResponse[AuthPayload]:
    if _email_exists(db, payload.email):
        raise EmailAlreadyExistsError(payload.email)

    family = db.query(Family).filter(Family.invite_code == payload.invite_code).first()
    if family is None:
        raise InvalidInviteCodeError(payload.invite_code)

    member = Member(
        family_id=family.id,
        email=payload.email,
        password_hash=hash_password(payload.password),
        display_name=payload.display_name,
        role=payload.role,
        birth_year=payload.birth_year,
        is_admin=False,
        large_text_mode=payload.birth_year is not None and payload.birth_year < 1960,
    )
    db.add(member)
    db.commit()
    db.refresh(member)

    tokens = create_token_pair(member.id, family.id)
    public_family = FamilyOut(id=family.id, family_name=family.family_name)
    return SuccessResponse(
        data=AuthPayload(family=public_family, member=MemberPublic.model_validate(member), **tokens)
    )
