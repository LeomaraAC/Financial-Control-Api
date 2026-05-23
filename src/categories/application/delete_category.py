from __future__ import annotations

from src.categories.domain.category_repository import CategoryRepository
from src.shared.exceptions import CategoryHasTransactionsError, CategoryNotFoundError


class DeleteCategoryUseCase:
    def __init__(self, category_repository: CategoryRepository) -> None:
        self.category_repository = category_repository

    def execute(self, *, category_id: int, user_id: int) -> None:
        existing_category = self.category_repository.get_by_id_for_user(category_id, user_id)
        if existing_category is None:
            raise CategoryNotFoundError("Category was not found.")

        if self.category_repository.has_transactions(category_id):
            raise CategoryHasTransactionsError(
                "Category cannot be deleted while transactions are linked to it."
            )

        self.category_repository.delete(category_id, user_id)
