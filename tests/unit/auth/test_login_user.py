from __future__ import annotations

from unittest.mock import Mock

import pytest

from src.auth.application.login_user import LoginUserUseCase
from src.auth.domain.user import User
from src.auth.domain.user_repository import UserRepository
from src.shared.exceptions import InvalidCredentialsError
from src.shared.jwt_service import JWTService


def test_login_user_returns_tokens_for_valid_credentials() -> None:
    repository = Mock(spec=UserRepository)
    repository.get_by_email.return_value = User(
        id=10,
        name="Maria",
        email="maria@example.com",
        password_hash="hashed-password",
    )
    password_checker = Mock(return_value=True)
    token_service = Mock(spec=JWTService)
    token_service.create_access_token.return_value = "access-token"
    token_service.create_refresh_token.return_value = "refresh-token"

    use_case = LoginUserUseCase(repository, password_checker, token_service)

    response = use_case.execute(email="maria@example.com", password="secret123")

    assert response["access_token"] == "access-token"
    assert response["refresh_token"] == "refresh-token"
    assert response["user"]["id"] == 10


def test_login_user_rejects_invalid_credentials() -> None:
    repository = Mock(spec=UserRepository)
    repository.get_by_email.return_value = User(
        id=10,
        name="Maria",
        email="maria@example.com",
        password_hash="hashed-password",
    )
    password_checker = Mock(return_value=False)
    token_service = Mock(spec=JWTService)

    use_case = LoginUserUseCase(repository, password_checker, token_service)

    with pytest.raises(InvalidCredentialsError):
        use_case.execute(email="maria@example.com", password="wrong")
