from __future__ import annotations

import bcrypt

from src.shared.exceptions import ValidationError


def hash_password(password: str) -> str:
    if not password or not password.strip():
        raise ValidationError("Password is required.")
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verify_password(password: str, password_hash: str) -> bool:
    if not password or not password_hash:
        return False
    return bcrypt.checkpw(password.encode("utf-8"), password_hash.encode("utf-8"))
