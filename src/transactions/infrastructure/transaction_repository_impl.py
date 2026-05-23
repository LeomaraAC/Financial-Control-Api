from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from src.shared.models import TransactionModel
from src.transactions.domain.transaction import Transaction
from src.transactions.domain.transaction_repository import TransactionRepository


class SQLAlchemyTransactionRepository(TransactionRepository):
    def __init__(self, session: Session) -> None:
        self.session = session

    def create(self, transaction: Transaction) -> Transaction:
        model = TransactionModel(
            description=transaction.description,
            amount=transaction.amount,
            date=transaction.date,
            category_id=transaction.category_id,
            type=transaction.transaction_type,
            user_id=transaction.user_id,
        )
        self.session.add(model)
        self.session.commit()
        self.session.refresh(model)
        return self._to_domain(model)

    def get_by_id_for_user(self, transaction_id: int, user_id: int) -> Transaction | None:
        statement = select(TransactionModel).where(
            TransactionModel.id == transaction_id,
            TransactionModel.user_id == user_id,
        )
        model = self.session.execute(statement).scalar_one_or_none()
        return self._to_domain(model) if model is not None else None

    def list_by_user(
        self,
        user_id: int,
        transaction_type: str | None = None,
        category_id: int | None = None,
    ) -> list[Transaction]:
        statement = select(TransactionModel).where(TransactionModel.user_id == user_id)

        if transaction_type is not None:
            statement = statement.where(TransactionModel.type == transaction_type)
        if category_id is not None:
            statement = statement.where(TransactionModel.category_id == category_id)

        statement = statement.order_by(TransactionModel.id.desc())
        models = self.session.execute(statement).scalars().all()
        return [self._to_domain(model) for model in models]

    def update(self, transaction: Transaction) -> Transaction:
        statement = select(TransactionModel).where(
            TransactionModel.id == transaction.id,
            TransactionModel.user_id == transaction.user_id,
        )
        model = self.session.execute(statement).scalar_one()
        model.description = transaction.description
        model.amount = transaction.amount
        model.date = transaction.date
        model.category_id = transaction.category_id
        model.type = transaction.transaction_type
        self.session.commit()
        self.session.refresh(model)
        return self._to_domain(model)

    def delete(self, transaction_id: int, user_id: int) -> None:
        statement = select(TransactionModel).where(
            TransactionModel.id == transaction_id,
            TransactionModel.user_id == user_id,
        )
        model = self.session.execute(statement).scalar_one()
        self.session.delete(model)
        self.session.commit()

    @staticmethod
    def _to_domain(model: TransactionModel) -> Transaction:
        return Transaction(
            id=model.id,
            description=model.description,
            amount=model.amount,
            date=model.date,
            category_id=model.category_id,
            transaction_type=model.type,
            user_id=model.user_id,
        )
