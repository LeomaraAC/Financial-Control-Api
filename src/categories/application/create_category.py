from __future__ import annotations

from src.categories.domain.category import Category
from src.categories.domain.category_repository import CategoryRepository


class CreateCategoryUseCase:
    def __init__(self, category_repository: CategoryRepository) -> None:
        self.category_repository = category_repository

    def execute(self, *, user_id: int, description: str) -> Category:
        category = Category(description=description, user_id=user_id)
        return self.category_repository.create(category)
