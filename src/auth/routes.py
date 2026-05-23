from __future__ import annotations

from flask import Blueprint, request
from flask_jwt_extended import get_jwt_identity, jwt_required

from src.auth.application.login_user import LoginUserUseCase
from src.auth.application.register_user import RegisterUserUseCase
from src.auth.infrastructure.security import hash_password, verify_password
from src.auth.infrastructure.user_repository_impl import SQLAlchemyUserRepository
from src.shared.database import get_session
from src.shared.jwt_service import JWTService

auth_blueprint = Blueprint("auth", __name__)


def _register_user_use_case() -> RegisterUserUseCase:
    repository = SQLAlchemyUserRepository(get_session())
    return RegisterUserUseCase(repository, hash_password)


def _login_user_use_case() -> LoginUserUseCase:
    repository = SQLAlchemyUserRepository(get_session())
    return LoginUserUseCase(repository, verify_password, JWTService())


@auth_blueprint.post("/register")
def register_user():
    """Register a new user.
    ---
    tags:
      - Auth
    consumes:
      - application/json
    produces:
      - application/json
    parameters:
      - in: body
        name: body
        required: true
        schema:
          type: object
          required:
            - name
            - email
            - password
          properties:
            name:
              type: string
              example: Maria Silva
            email:
              type: string
              example: maria@example.com
            password:
              type: string
              example: secret123
    responses:
      201:
        description: User created
        schema:
          type: object
          properties:
            id:
              type: integer
              example: 1
            name:
              type: string
              example: Maria Silva
            email:
              type: string
              example: maria@example.com
    """
    payload = request.get_json(silent=True) or {}
    user = _register_user_use_case().execute(
        name=payload.get("name", ""),
        email=payload.get("email", ""),
        password=payload.get("password", ""),
    )
    return user.to_dict(), 201


@auth_blueprint.post("/login")
def login_user():
    """Authenticate a user.
    ---
    tags:
      - Auth
    consumes:
      - application/json
    produces:
      - application/json
    parameters:
      - in: body
        name: body
        required: true
        schema:
          type: object
          required:
            - email
            - password
          properties:
            email:
              type: string
              example: maria@example.com
            password:
              type: string
              example: secret123
    responses:
      200:
        description: Authenticated user
        schema:
          type: object
          properties:
            access_token:
              type: string
            refresh_token:
              type: string
            user:
              type: object
              properties:
                id:
                  type: integer
                  example: 1
                name:
                  type: string
                  example: Maria Silva
                email:
                  type: string
                  example: maria@example.com
    """
    payload = request.get_json(silent=True) or {}
    response = _login_user_use_case().execute(
        email=payload.get("email", ""),
        password=payload.get("password", ""),
    )
    return response, 200


@auth_blueprint.post("/refresh")
@jwt_required(refresh=True)
def refresh_token():
    """Create a new access token.
    ---
    tags:
      - Auth
    produces:
      - application/json
    security:
      - Bearer: []
    responses:
      200:
        description: Refreshed access token
        schema:
          type: object
          properties:
            access_token:
              type: string
    """
    user_id = int(get_jwt_identity())
    access_token = JWTService().create_access_token(user_id)
    return {"access_token": access_token}, 200
