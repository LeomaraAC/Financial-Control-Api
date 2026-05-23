from __future__ import annotations

from collections.abc import Callable

from src.auth.domain.user_repository import UserRepository
from src.shared.exceptions import InvalidCredentialsError, ValidationError
from src.shared.jwt_service import JWTService


class LoginUserUseCase:
    def __init__(
        self,
        user_repository: UserRepository,
        password_checker: Callable[[str, str], bool],
        token_service: JWTService,
    ) -> None:
        self.user_repository = user_repository
        self.password_checker = password_checker
        self.token_service = token_service

    def execute(self, *, email: str, password: str) -> dict:
        if not password or not password.strip():
            raise ValidationError("Password is required.")

        normalized_email = email.strip().lower()
        user = self.user_repository.get_by_email(normalized_email)

        if user is None or not self.password_checker(password, user.password_hash):
            raise InvalidCredentialsError("Invalid email or password.")

        return {
            "access_token": self.token_service.create_access_token(user.id),
            "refresh_token": self.token_service.create_refresh_token(user.id),
            "user": user.to_dict(),
        }
