from __future__ import annotations

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from src.auth.domain.user import User
from src.auth.domain.user_repository import UserRepository
from src.shared.models import UserModel


class SQLAlchemyUserRepository(UserRepository):
    def __init__(self, session: Session) -> None:
        self.session = session

    def get_by_email(self, email: str) -> User | None:
        statement = select(UserModel).where(func.lower(UserModel.email) == email.lower())
        model = self.session.execute(statement).scalar_one_or_none()
        return self._to_domain(model) if model is not None else None

    def get_by_id(self, user_id: int) -> User | None:
        model = self.session.get(UserModel, user_id)
        return self._to_domain(model) if model is not None else None

    def create(self, user: User) -> User:
        model = UserModel(name=user.name, email=user.email, password=user.password_hash)
        self.session.add(model)
        self.session.commit()
        self.session.refresh(model)
        return self._to_domain(model)

    @staticmethod
    def _to_domain(model: UserModel) -> User:
        return User(
            id=model.id,
            name=model.name,
            email=model.email,
            password_hash=model.password,
        )
