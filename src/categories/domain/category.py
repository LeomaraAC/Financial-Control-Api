from __future__ import annotations

from dataclasses import dataclass

from src.shared.exceptions import ValidationError


@dataclass(slots=True)
class Category:
    description: str
    user_id: int
    id: int | None = None

    def __post_init__(self) -> None:
        self.description = self.description.strip()
        if not self.description:
            raise ValidationError("Category description is required.")
        if self.user_id <= 0:
            raise ValidationError("User id must be a positive integer.")

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "description": self.description,
            "user_id": self.user_id,
        }
