from datetime import datetime

from pydantic import BaseModel, field_validator

from app.schemas.common import ORMModel


class FamilyCreateRequest(BaseModel):
    family_name: str
    admin_email: str
    admin_password: str
    admin_display_name: str
    admin_role: str | None = None

    @field_validator("admin_email")
    @classmethod
    def normalize_email(cls, value: str) -> str:
        value = value.strip().lower()
        if "@" not in value:
            raise ValueError("valid email is required")
        return value


class FamilyJoinRequest(BaseModel):
    invite_code: str
    email: str
    password: str
    display_name: str
    role: str | None = None
    birth_year: int | None = None

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value: str) -> str:
        value = value.strip().lower()
        if "@" not in value:
            raise ValueError("valid email is required")
        return value

    @field_validator("invite_code")
    @classmethod
    def normalize_invite_code(cls, value: str) -> str:
        return value.strip().upper()


class FamilyOut(ORMModel):
    id: int
    family_name: str
    invite_code: str | None = None
    created_at: datetime | None = None


class MemberPublic(ORMModel):
    id: int
    email: str | None = None
    display_name: str
    role: str | None = None
    birth_year: int | None = None
    avatar_url: str | None = None
    is_admin: bool = False
    large_text_mode: bool = False


class AuthPayload(BaseModel):
    family: FamilyOut
    member: MemberPublic
    access_token: str
    refresh_token: str
