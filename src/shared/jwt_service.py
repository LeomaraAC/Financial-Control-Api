from __future__ import annotations

from flask_jwt_extended import create_access_token, create_refresh_token


class JWTService:
    def create_access_token(self, user_id: int) -> str:
        return create_access_token(identity=str(user_id))

    def create_refresh_token(self, user_id: int) -> str:
        return create_refresh_token(identity=str(user_id))
