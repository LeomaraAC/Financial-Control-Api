from __future__ import annotations

from src.shared.exceptions import TransactionNotFoundError
from src.transactions.domain.transaction_repository import TransactionRepository


class GetTransactionUseCase:
    def __init__(self, transaction_repository: TransactionRepository) -> None:
        self.transaction_repository = transaction_repository

    def execute(self, *, transaction_id: int, user_id: int):
        transaction = self.transaction_repository.get_by_id_for_user(transaction_id, user_id)
        if transaction is None:
            raise TransactionNotFoundError("Transaction was not found.")
        return transaction
