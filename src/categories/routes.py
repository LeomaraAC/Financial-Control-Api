from __future__ import annotations

from flask import Blueprint, request
from flask_jwt_extended import get_jwt_identity, jwt_required

from src.categories.application.create_category import CreateCategoryUseCase
from src.categories.application.delete_category import DeleteCategoryUseCase
from src.categories.application.list_categories import ListCategoriesUseCase
from src.categories.application.update_category import UpdateCategoryUseCase
from src.categories.infrastructure.category_repository_impl import SQLAlchemyCategoryRepository
from src.shared.database import get_session

categories_blueprint = Blueprint("categories", __name__)


def _repository() -> SQLAlchemyCategoryRepository:
    return SQLAlchemyCategoryRepository(get_session())


def _user_id() -> int:
    return int(get_jwt_identity())


@categories_blueprint.get("/")
@jwt_required()
def list_categories():
    """List categories for the authenticated user.
    ---
    tags:
      - Categories
    produces:
      - application/json
    security:
      - Bearer: []
    responses:
      200:
        description: User categories
        schema:
          type: object
          properties:
            items:
              type: array
              items:
                type: object
                properties:
                  id:
                    type: integer
                    example: 1
                  description:
                    type: string
                    example: Food
                  user_id:
                    type: integer
                    example: 7
    """
    categories = ListCategoriesUseCase(_repository()).execute(user_id=_user_id())
    return {"items": [category.to_dict() for category in categories]}, 200


@categories_blueprint.post("/")
@jwt_required()
def create_category():
    """Create a category.
    ---
    tags:
      - Categories
    consumes:
      - application/json
    produces:
      - application/json
    security:
      - Bearer: []
    parameters:
      - in: body
        name: body
        required: true
        schema:
          type: object
          required:
            - description
          properties:
            description:
              type: string
              example: Food
    responses:
      201:
        description: Created category
        schema:
          type: object
          properties:
            id:
              type: integer
              example: 1
            description:
              type: string
              example: Food
            user_id:
              type: integer
              example: 7
    """
    payload = request.get_json(silent=True) or {}
    category = CreateCategoryUseCase(_repository()).execute(
        user_id=_user_id(),
        description=payload.get("description", ""),
    )
    return category.to_dict(), 201


@categories_blueprint.put("/<int:category_id>")
@jwt_required()
def update_category(category_id: int):
    """Update a category.
    ---
    tags:
      - Categories
    consumes:
      - application/json
    produces:
      - application/json
    security:
      - Bearer: []
    parameters:
      - name: category_id
        in: path
        type: integer
        required: true
        description: Category identifier.
      - in: body
        name: body
        required: true
        schema:
          type: object
          required:
            - description
          properties:
            description:
              type: string
              example: Groceries
    responses:
      200:
        description: Updated category
        schema:
          type: object
          properties:
            id:
              type: integer
              example: 1
            description:
              type: string
              example: Groceries
            user_id:
              type: integer
              example: 7
    """
    payload = request.get_json(silent=True) or {}
    category = UpdateCategoryUseCase(_repository()).execute(
        category_id=category_id,
        user_id=_user_id(),
        description=payload.get("description", ""),
    )
    return category.to_dict(), 200


@categories_blueprint.delete("/<int:category_id>")
@jwt_required()
def delete_category(category_id: int):
    """Delete a category.
    ---
    tags:
      - Categories
    security:
      - Bearer: []
    parameters:
      - name: category_id
        in: path
        type: integer
        required: true
        description: Category identifier.
    responses:
      204:
        description: Category deleted
    """
    DeleteCategoryUseCase(_repository()).execute(category_id=category_id, user_id=_user_id())
    return "", 204
