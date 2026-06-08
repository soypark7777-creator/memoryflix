from pydantic import BaseModel

from app.schemas.common import ORMModel


class MemberSummary(ORMModel):
    id: int
    display_name: str
    role: str | None = None
    birth_year: int | None = None
    avatar_url: str | None = None
    large_text_mode: bool = False
    is_admin: bool = False


class MemberUpdate(BaseModel):
    display_name: str | None = None
    avatar_url: str | None = None
    large_text_mode: bool | None = None


class MemberList(BaseModel):
    items: list[MemberSummary]
