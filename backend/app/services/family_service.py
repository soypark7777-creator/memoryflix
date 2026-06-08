from sqlalchemy.orm import Session

from app.models.family import Family
from app.utils.invite_code import generate_invite_code


def create_family_with_unique_invite_code(db: Session, family_name: str) -> Family:
    for _ in range(20):
        invite_code = generate_invite_code(family_name)
        if not db.query(Family).filter(Family.invite_code == invite_code).first():
            return Family(family_name=family_name, invite_code=invite_code)
    raise RuntimeError("Could not generate a unique invite code")
