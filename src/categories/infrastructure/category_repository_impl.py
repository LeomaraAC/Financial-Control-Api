from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from src.categories.domain.category import Category
from src.categories.domain.category_repository import CategoryRepository
from src.shared.models import CategoryModel, TransactionModel


class SQLAlchemyCategoryRepository(CategoryRepository):
    def __init__(self, session: Session) -> None:
        self.session = session

    def create(self, category: Category) -> Category:
        model = CategoryModel(description=category.description, user_id=category.user_id)
        self.session.add(model)
        self.session.commit()
        self.session.refresh(model)
        return self._to_domain(model)

    def list_by_user(self, user_id: int) -> list[Category]:
        statement = (
            select(CategoryModel)
            .where(CategoryModel.user_id == user_id)
            .order_by(CategoryModel.id.asc())
        )
        models = self.session.execute(statement).scalars().all()
        return [self._to_domain(model) for model in models]

    def get_by_id_for_user(self, category_id: int, user_id: int) -> Category | None:
        statement = select(CategoryModel).where(
            CategoryModel.id == category_id,
            CategoryModel.user_id == user_id,
        )
        model = self.session.execute(statement).scalar_one_or_none()
        return self._to_domain(model) if model is not None else None

    def update(self, category: Category) -> Category:
        statement = select(CategoryModel).where(
            CategoryModel.id == category.id,
            CategoryModel.user_id == category.user_id,
        )
        model = self.session.execute(statement).scalar_one()
        model.description = category.description
        self.session.commit()
        self.session.refresh(model)
        return self._to_domain(model)

    def delete(self, category_id: int, user_id: int) -> None:
        statement = select(CategoryModel).where(
            CategoryModel.id == category_id,
            CategoryModel.user_id == user_id,
        )
        model = self.session.execute(statement).scalar_one()
        self.session.delete(model)
        self.session.commit()

    def has_transactions(self, category_id: int) -> bool:
        statement = (
            select(TransactionModel.id)
            .where(TransactionModel.category_id == category_id)
            .limit(1)
        )
        return self.session.execute(statement).first() is not None

    @staticmethod
    def _to_domain(model: CategoryModel) -> Category:
        return Category(id=model.id, description=model.description, user_id=model.user_id)
