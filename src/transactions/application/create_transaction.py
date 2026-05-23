from __future__ import annotations

from src.categories.domain.category_repository import CategoryRepository
from src.shared.exceptions import CategoryNotFoundError
from src.transactions.domain.transaction import Transaction
from src.transactions.domain.transaction_repository import TransactionRepository


class CreateTransactionUseCase:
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
        description: str,
        amount,
        date,
        category_id: int,
        transaction_type: str,
        user_id: int,
    ) -> Transaction:
        category = self.category_repository.get_by_id_for_user(category_id, user_id)
        if category is None:
            raise CategoryNotFoundError("Category was not found for this user.")

        transaction = Transaction(
            description=description,
            amount=amount,
            date=date,
            category_id=category.id,
            transaction_type=transaction_type,
            user_id=user_id,
        )
        return self.transaction_repository.create(transaction)
