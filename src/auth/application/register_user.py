from __future__ import annotations

from collections.abc import Callable

from src.auth.domain.user import User
from src.auth.domain.user_repository import UserRepository
from src.shared.exceptions import UserAlreadyExistsError, ValidationError


class RegisterUserUseCase:
    def __init__(
        self,
        user_repository: UserRepository,
        password_hasher: Callable[[str], str],
    ) -> None:
        self.user_repository = user_repository
        self.password_hasher = password_hasher

    def execute(self, *, name: str, email: str, password: str) -> User:
        if not password or not password.strip():
            raise ValidationError("Password is required.")

        normalized_email = email.strip().lower()
        existing_user = self.user_repository.get_by_email(normalized_email)
        if existing_user is not None:
            raise UserAlreadyExistsError("Email is already registered.")

        password_hash = self.password_hasher(password)
        user = User(name=name, email=normalized_email, password_hash=password_hash)
        return self.user_repository.create(user)
