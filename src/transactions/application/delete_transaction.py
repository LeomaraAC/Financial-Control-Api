from __future__ import annotations

from src.shared.exceptions import TransactionNotFoundError
from src.transactions.domain.transaction_repository import TransactionRepository


class DeleteTransactionUseCase:
    def __init__(self, transaction_repository: TransactionRepository) -> None:
        self.transaction_repository = transaction_repository

    def execute(self, *, transaction_id: int, user_id: int) -> None:
        existing_transaction = self.transaction_repository.get_by_id_for_user(
            transaction_id,
            user_id,
        )
        if existing_transaction is None:
            raise TransactionNotFoundError("Transaction was not found.")

        self.transaction_repository.delete(transaction_id, user_id)
