from __future__ import annotations

from dataclasses import dataclass

from src.shared.exceptions import ValidationError


@dataclass(slots=True)
class User:
    name: str
    email: str
    password_hash: str
    id: int | None = None

    def __post_init__(self) -> None:
        self.name = self.name.strip()
        self.email = self.email.strip().lower()
        self.password_hash = self.password_hash.strip()

        if not self.name:
            raise ValidationError("Name is required.")
        if not self.email:
            raise ValidationError("Email is required.")
        if not self.password_hash:
            raise ValidationError("Password hash is required.")

    def to_dict(self) -> dict:
        return {"id": self.id, "name": self.name, "email": self.email}
