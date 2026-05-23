from __future__ import annotations

from unittest.mock import Mock

import pytest

from src.categories.application.create_category import CreateCategoryUseCase
from src.categories.application.delete_category import DeleteCategoryUseCase
from src.categories.application.list_categories import ListCategoriesUseCase
from src.categories.application.update_category import UpdateCategoryUseCase
from src.categories.domain.category import Category
from src.categories.domain.category_repository import CategoryRepository
from src.shared.exceptions import CategoryHasTransactionsError, CategoryNotFoundError


def test_create_category_returns_persisted_category() -> None:
    repository = Mock(spec=CategoryRepository)
    repository.create.side_effect = lambda category: Category(
        id=1,
        description=category.description,
        user_id=category.user_id,
    )

    category = CreateCategoryUseCase(repository).execute(user_id=5, description="Food")

    assert category.id == 1
    assert category.description == "Food"


def test_update_category_raises_when_category_does_not_exist() -> None:
    repository = Mock(spec=CategoryRepository)
    repository.get_by_id_for_user.return_value = None

    with pytest.raises(CategoryNotFoundError):
        UpdateCategoryUseCase(repository).execute(
            category_id=1,
            user_id=5,
            description="Rent",
        )


def test_delete_category_rejects_categories_with_transactions() -> None:
    repository = Mock(spec=CategoryRepository)
    repository.get_by_id_for_user.return_value = Category(
        id=3,
        description="Food",
        user_id=5,
    )
    repository.has_transactions.return_value = True

    with pytest.raises(CategoryHasTransactionsError):
        DeleteCategoryUseCase(repository).execute(category_id=3, user_id=5)


def test_list_categories_returns_repository_result() -> None:
    repository = Mock(spec=CategoryRepository)
    repository.list_by_user.return_value = [Category(id=1, description="Food", user_id=5)]

    categories = ListCategoriesUseCase(repository).execute(user_id=5)

    assert len(categories) == 1
    assert categories[0].description == "Food"
