from typing import Annotated

from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.database import get_db
from app.exceptions import TokenInvalidError
from app.models.member import Member
from app.services.auth_service import decode_token

bearer_scheme = HTTPBearer(auto_error=False)


def get_current_user(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer_scheme)],
    db: Annotated[Session, Depends(get_db)],
) -> Member:
    if credentials is None:
        raise TokenInvalidError()
    payload = decode_token(credentials.credentials, expected_type="access")
    member = db.get(Member, int(payload["sub"]))
    if member is None:
        raise TokenInvalidError()
    return member
