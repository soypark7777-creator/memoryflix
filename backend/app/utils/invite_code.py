import secrets
import string
from datetime import datetime


def generate_invite_code(family_name: str) -> str:
    letters = "".join(ch for ch in family_name.upper() if ch.isascii() and ch.isalpha())
    prefix = (letters[:3] or "FAM").ljust(3, "X")
    year = datetime.now().year
    suffix = "".join(secrets.choice(string.ascii_uppercase + string.digits) for _ in range(4))
    return f"{prefix}-{year}-{suffix}"
