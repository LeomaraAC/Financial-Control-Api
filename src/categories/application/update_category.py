from __future__ import annotations

from src.categories.domain.category import Category
from src.categories.domain.category_repository import CategoryRepository
from src.shared.exceptions import CategoryNotFoundError


class UpdateCategoryUseCase:
    def __init__(self, category_repository: CategoryRepository) -> None:
        self.category_repository = category_repository

    def execute(self, *, category_id: int, user_id: int, description: str) -> Category:
        existing_category = self.category_repository.get_by_id_for_user(category_id, user_id)
        if existing_category is None:
            raise CategoryNotFoundError("Category was not found.")

        updated_category = Category(
            id=existing_category.id,
            description=description,
            user_id=existing_category.user_id,
        )
        return self.category_repository.update(updated_category)
