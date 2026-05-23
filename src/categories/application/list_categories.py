from __future__ import annotations

from src.categories.domain.category_repository import CategoryRepository


class ListCategoriesUseCase:
    def __init__(self, category_repository: CategoryRepository) -> None:
        self.category_repository = category_repository

    def execute(self, *, user_id: int):
        return self.category_repository.list_by_user(user_id)
