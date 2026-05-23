from __future__ import annotations

from abc import ABC, abstractmethod

from src.categories.domain.category import Category


class CategoryRepository(ABC):
    @abstractmethod
    def create(self, category: Category) -> Category:
        raise NotImplementedError

    @abstractmethod
    def list_by_user(self, user_id: int) -> list[Category]:
        raise NotImplementedError

    @abstractmethod
    def get_by_id_for_user(self, category_id: int, user_id: int) -> Category | None:
        raise NotImplementedError

    @abstractmethod
    def update(self, category: Category) -> Category:
        raise NotImplementedError

    @abstractmethod
    def delete(self, category_id: int, user_id: int) -> None:
        raise NotImplementedError

    @abstractmethod
    def has_transactions(self, category_id: int) -> bool:
        raise NotImplementedError
