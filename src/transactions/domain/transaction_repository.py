from __future__ import annotations

from abc import ABC, abstractmethod

from src.transactions.domain.transaction import Transaction


class TransactionRepository(ABC):
    @abstractmethod
    def create(self, transaction: Transaction) -> Transaction:
        raise NotImplementedError

    @abstractmethod
    def get_by_id_for_user(self, transaction_id: int, user_id: int) -> Transaction | None:
        raise NotImplementedError

    @abstractmethod
    def list_by_user(
        self,
        user_id: int,
        transaction_type: str | None = None,
        category_id: int | None = None,
    ) -> list[Transaction]:
        raise NotImplementedError

    @abstractmethod
    def update(self, transaction: Transaction) -> Transaction:
        raise NotImplementedError

    @abstractmethod
    def delete(self, transaction_id: int, user_id: int) -> None:
        raise NotImplementedError
