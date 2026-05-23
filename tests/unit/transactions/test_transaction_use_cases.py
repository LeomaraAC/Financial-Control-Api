from __future__ import annotations

from decimal import Decimal
from unittest.mock import Mock

import pytest

from src.categories.domain.category import Category
from src.categories.domain.category_repository import CategoryRepository
from src.shared.exceptions import CategoryNotFoundError, TransactionNotFoundError
from src.transactions.application.create_transaction import CreateTransactionUseCase
from src.transactions.application.get_transaction import GetTransactionUseCase
from src.transactions.application.list_transactions import ListTransactionsUseCase
from src.transactions.application.update_transaction import UpdateTransactionUseCase
from src.transactions.domain.transaction import Transaction
from src.transactions.domain.transaction_repository import TransactionRepository


def test_create_transaction_requires_category_owned_by_user() -> None:
    transaction_repository = Mock(spec=TransactionRepository)
    category_repository = Mock(spec=CategoryRepository)
    category_repository.get_by_id_for_user.return_value = None

    with pytest.raises(CategoryNotFoundError):
        CreateTransactionUseCase(transaction_repository, category_repository).execute(
            description="Salary",
            amount="100.00",
            date="2026-05-22",
            category_id=99,
            transaction_type="R",
            user_id=4,
        )


def test_create_transaction_persists_transaction() -> None:
    transaction_repository = Mock(spec=TransactionRepository)
    category_repository = Mock(spec=CategoryRepository)
    category_repository.get_by_id_for_user.return_value = Category(
        id=2,
        description="Salary",
        user_id=4,
    )
    transaction_repository.create.side_effect = lambda transaction: Transaction(
        id=10,
        description=transaction.description,
        amount=transaction.amount,
        date=transaction.date,
        category_id=transaction.category_id,
        transaction_type=transaction.transaction_type,
        user_id=transaction.user_id,
    )

    transaction = CreateTransactionUseCase(
        transaction_repository,
        category_repository,
    ).execute(
        description="Salary",
        amount="100.00",
        date="2026-05-22",
        category_id=2,
        transaction_type="R",
        user_id=4,
    )

    assert transaction.id == 10
    assert transaction.amount == Decimal("100.00")
    assert transaction.date.isoformat() == "2026-05-22"


def test_get_transaction_raises_when_not_found() -> None:
    transaction_repository = Mock(spec=TransactionRepository)
    transaction_repository.get_by_id_for_user.return_value = None

    with pytest.raises(TransactionNotFoundError):
        GetTransactionUseCase(transaction_repository).execute(transaction_id=1, user_id=3)


def test_update_transaction_validates_replacement_category() -> None:
    transaction_repository = Mock(spec=TransactionRepository)
    category_repository = Mock(spec=CategoryRepository)
    transaction_repository.get_by_id_for_user.return_value = Transaction(
        id=5,
        description="Groceries",
        amount="25.00",
        date="2026-05-20",
        category_id=1,
        transaction_type="D",
        user_id=3,
    )
    category_repository.get_by_id_for_user.return_value = None

    with pytest.raises(CategoryNotFoundError):
        UpdateTransactionUseCase(transaction_repository, category_repository).execute(
            transaction_id=5,
            user_id=3,
            category_id=9,
        )


def test_update_transaction_reuses_existing_date_when_not_in_payload() -> None:
    transaction_repository = Mock(spec=TransactionRepository)
    category_repository = Mock(spec=CategoryRepository)
    existing_transaction = Transaction(
        id=5,
        description="Groceries",
        amount="25.00",
        date="2026-05-20",
        category_id=1,
        transaction_type="D",
        user_id=3,
    )
    transaction_repository.get_by_id_for_user.return_value = existing_transaction
    transaction_repository.update.side_effect = lambda transaction: transaction
    category_repository.get_by_id_for_user.return_value = Category(
        id=1,
        description="Food",
        user_id=3,
    )

    transaction = UpdateTransactionUseCase(
        transaction_repository,
        category_repository,
    ).execute(
        transaction_id=5,
        user_id=3,
        description="Weekly groceries",
    )

    assert transaction.date.isoformat() == "2026-05-20"


def test_list_transactions_passes_filters_to_repository() -> None:
    transaction_repository = Mock(spec=TransactionRepository)
    transaction_repository.list_by_user.return_value = []

    ListTransactionsUseCase(transaction_repository).execute(
        user_id=3,
        transaction_type="d",
        category_id=7,
    )

    transaction_repository.list_by_user.assert_called_once_with(
        3,
        transaction_type="D",
        category_id=7,
    )
