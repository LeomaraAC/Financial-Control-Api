from __future__ import annotations

from src.shared.exceptions import ValidationError
from src.transactions.domain.transaction_repository import TransactionRepository


class ListTransactionsUseCase:
    def __init__(self, transaction_repository: TransactionRepository) -> None:
        self.transaction_repository = transaction_repository

    def execute(
        self,
        *,
        user_id: int,
        transaction_type: str | None = None,
        category_id: int | None = None,
    ):
        normalized_type = transaction_type.upper() if transaction_type else None
        if normalized_type is not None and normalized_type not in {"R", "D"}:
            raise ValidationError("Transaction type must be 'R' or 'D'.")

        return self.transaction_repository.list_by_user(
            user_id,
            transaction_type=normalized_type,
            category_id=category_id,
        )
