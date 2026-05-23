from __future__ import annotations

from src.categories.domain.category_repository import CategoryRepository
from src.shared.exceptions import CategoryNotFoundError, TransactionNotFoundError
from src.transactions.domain.transaction import Transaction
from src.transactions.domain.transaction_repository import TransactionRepository


class UpdateTransactionUseCase:
    def __init__(
        self,
        transaction_repository: TransactionRepository,
        category_repository: CategoryRepository,
    ) -> None:
        self.transaction_repository = transaction_repository
        self.category_repository = category_repository

    def execute(
        self,
        *,
        transaction_id: int,
        user_id: int,
        description: str | None = None,
        amount=None,
        date=None,
        category_id: int | None = None,
        transaction_type: str | None = None,
    ) -> Transaction:
        existing_transaction = self.transaction_repository.get_by_id_for_user(
            transaction_id,
            user_id,
        )
        if existing_transaction is None:
            raise TransactionNotFoundError("Transaction was not found.")

        resolved_category_id = category_id or existing_transaction.category_id
        category = self.category_repository.get_by_id_for_user(resolved_category_id, user_id)
        if category is None:
            raise CategoryNotFoundError("Category was not found for this user.")

        updated_transaction = Transaction(
            id=existing_transaction.id,
            description=description or existing_transaction.description,
            amount=amount if amount is not None else existing_transaction.amount,
            date=date or existing_transaction.date,
            category_id=resolved_category_id,
            transaction_type=transaction_type or existing_transaction.transaction_type,
            user_id=user_id,
        )
        return self.transaction_repository.update(updated_transaction)
