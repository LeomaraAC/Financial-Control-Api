from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal, InvalidOperation

from src.shared.exceptions import ValidationError


@dataclass(slots=True)
class Transaction:
    description: str
    amount: Decimal | str | int | float
    category_id: int
    transaction_type: str
    user_id: int
    id: int | None = None

    def __post_init__(self) -> None:
        self.description = self.description.strip()
        if not self.description:
            raise ValidationError("Transaction description is required.")

        try:
            self.amount = Decimal(str(self.amount))
        except (InvalidOperation, ValueError) as error:
            raise ValidationError("Transaction amount must be a valid decimal.") from error

        if self.amount <= Decimal("0"):
            raise ValidationError("Transaction amount must be greater than zero.")
        if self.category_id <= 0:
            raise ValidationError("Category id must be a positive integer.")
        if self.user_id <= 0:
            raise ValidationError("User id must be a positive integer.")

        self.transaction_type = self.transaction_type.strip().upper()
        if self.transaction_type not in {"R", "D"}:
            raise ValidationError("Transaction type must be 'R' or 'D'.")

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "description": self.description,
            "amount": f"{self.amount:.2f}",
            "category_id": self.category_id,
            "type": self.transaction_type,
            "user_id": self.user_id,
        }
