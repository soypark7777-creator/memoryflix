from app.exceptions import NotYourFamilyError
from app.models.member import Member


def ensure_same_family(member: Member, family_id: int) -> None:
    if member.family_id != family_id:
        raise NotYourFamilyError()
