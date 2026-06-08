from pydantic import BaseModel, field_validator

from app.schemas.family import FamilyOut, MemberPublic


class LoginRequest(BaseModel):
    email: str
    password: str

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value: str) -> str:
        return value.strip().lower()


class RefreshRequest(BaseModel):
    refresh_token: str


class TokenPair(BaseModel):
    access_token: str
    refresh_token: str


class MePayload(BaseModel):
    member: MemberPublic
    family: FamilyOut


class LoginPayload(MePayload):
    access_token: str
    refresh_token: str
