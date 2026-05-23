from __future__ import annotations

from unittest.mock import Mock

import pytest

from src.auth.application.register_user import RegisterUserUseCase
from src.auth.domain.user import User
from src.auth.domain.user_repository import UserRepository
from src.shared.exceptions import UserAlreadyExistsError


def test_register_user_hashes_password_and_persists_user() -> None:
    repository = Mock(spec=UserRepository)
    repository.get_by_email.return_value = None
    repository.create.side_effect = lambda user: User(
        id=1,
        name=user.name,
        email=user.email,
        password_hash=user.password_hash,
    )
    password_hasher = Mock(return_value="hashed-password")

    use_case = RegisterUserUseCase(repository, password_hasher)

    user = use_case.execute(
        name="Maria",
        email="Maria@Example.com",
        password="secret123",
    )

    assert user.id == 1
    assert user.email == "maria@example.com"
    assert user.password_hash == "hashed-password"
    password_hasher.assert_called_once_with("secret123")
    repository.create.assert_called_once()


def test_register_user_rejects_duplicated_email() -> None:
    repository = Mock(spec=UserRepository)
    repository.get_by_email.return_value = User(
        id=1,
        name="Maria",
        email="maria@example.com",
        password_hash="hashed-password",
    )

    use_case = RegisterUserUseCase(repository, Mock())

    with pytest.raises(UserAlreadyExistsError):
        use_case.execute(
            name="Maria",
            email="maria@example.com",
            password="secret123",
        )
