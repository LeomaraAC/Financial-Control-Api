from __future__ import annotations

from flask import Blueprint, request
from flask_jwt_extended import get_jwt_identity, jwt_required

from src.categories.infrastructure.category_repository_impl import SQLAlchemyCategoryRepository
from src.shared.database import get_session
from src.transactions.application.create_transaction import CreateTransactionUseCase
from src.transactions.application.delete_transaction import DeleteTransactionUseCase
from src.transactions.application.get_transaction import GetTransactionUseCase
from src.transactions.application.list_transactions import ListTransactionsUseCase
from src.transactions.application.update_transaction import UpdateTransactionUseCase
from src.transactions.infrastructure.transaction_repository_impl import (
    SQLAlchemyTransactionRepository,
)

transactions_blueprint = Blueprint("transactions", __name__)


def _transaction_repository() -> SQLAlchemyTransactionRepository:
    return SQLAlchemyTransactionRepository(get_session())


def _category_repository() -> SQLAlchemyCategoryRepository:
    return SQLAlchemyCategoryRepository(get_session())


def _user_id() -> int:
    return int(get_jwt_identity())


def _resolve_category_id(payload: dict) -> int | None:
    return payload.get("category_id") or payload.get("categorie_id")


@transactions_blueprint.get("/")
@jwt_required()
def list_transactions():
    """List transactions for the authenticated user.
    ---
    tags:
      - Transactions
    produces:
      - application/json
    security:
      - Bearer: []
    parameters:
      - name: type
        in: query
        type: string
        enum:
          - R
          - D
        required: false
        description: Filter by transaction type.
      - name: category_id
        in: query
        type: integer
        required: false
        description: Filter by category identifier.
    responses:
      200:
        description: User transactions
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
                    example: Rent
                  amount:
                    type: string
                    example: "850.00"
                  date:
                    type: string
                    format: date
                    example: "2026-05-22"
                  category_id:
                    type: integer
                    example: 3
                  type:
                    type: string
                    example: D
                  user_id:
                    type: integer
                    example: 7
    """
    query_params = request.args
    category_id = query_params.get("category_id") or query_params.get("categorie_id")
    transactions = ListTransactionsUseCase(_transaction_repository()).execute(
        user_id=_user_id(),
        transaction_type=query_params.get("type"),
        category_id=int(category_id) if category_id is not None else None,
    )
    return {"items": [transaction.to_dict() for transaction in transactions]}, 200


@transactions_blueprint.post("/")
@jwt_required()
def create_transaction():
    """Create a transaction.
    ---
    tags:
      - Transactions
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
            - amount
            - date
            - category_id
            - type
          properties:
            description:
              type: string
              example: Rent
            amount:
              type: string
              example: "850.00"
            date:
              type: string
              format: date
              example: "2026-05-22"
            category_id:
              type: integer
              example: 3
            type:
              type: string
              enum:
                - R
                - D
              example: D
    responses:
      201:
        description: Created transaction
        schema:
          type: object
          properties:
            id:
              type: integer
              example: 1
            description:
              type: string
              example: Rent
            amount:
              type: string
              example: "850.00"
            date:
              type: string
              format: date
              example: "2026-05-22"
            category_id:
              type: integer
              example: 3
            type:
              type: string
              example: D
            user_id:
              type: integer
              example: 7
    """
    payload = request.get_json(silent=True) or {}
    transaction = CreateTransactionUseCase(
        _transaction_repository(),
        _category_repository(),
    ).execute(
        description=payload.get("description", ""),
        amount=payload.get("amount", "0"),
      date=payload.get("date", ""),
        category_id=int(_resolve_category_id(payload) or 0),
        transaction_type=payload.get("type", ""),
        user_id=_user_id(),
    )
    return transaction.to_dict(), 201


@transactions_blueprint.get("/<int:transaction_id>")
@jwt_required()
def get_transaction(transaction_id: int):
    """Get transaction details.
    ---
    tags:
      - Transactions
    produces:
      - application/json
    security:
      - Bearer: []
    parameters:
      - name: transaction_id
        in: path
        type: integer
        required: true
        description: Transaction identifier.
    responses:
      200:
        description: Transaction details
        schema:
          type: object
          properties:
            id:
              type: integer
              example: 1
            description:
              type: string
              example: Rent
            amount:
              type: string
              example: "850.00"
            date:
              type: string
              format: date
              example: "2026-05-22"
            category_id:
              type: integer
              example: 3
            type:
              type: string
              example: D
            user_id:
              type: integer
              example: 7
    """
    transaction = GetTransactionUseCase(_transaction_repository()).execute(
        transaction_id=transaction_id,
        user_id=_user_id(),
    )
    return transaction.to_dict(), 200


@transactions_blueprint.put("/<int:transaction_id>")
@jwt_required()
def update_transaction(transaction_id: int):
    """Update a transaction.
    ---
    tags:
      - Transactions
    consumes:
      - application/json
    produces:
      - application/json
    security:
      - Bearer: []
    parameters:
      - name: transaction_id
        in: path
        type: integer
        required: true
        description: Transaction identifier.
      - in: body
        name: body
        required: true
        schema:
          type: object
          properties:
            description:
              type: string
              example: Updated rent
            amount:
              type: string
              example: "900.00"
            date:
              type: string
              format: date
              example: "2026-05-23"
            category_id:
              type: integer
              example: 3
            type:
              type: string
              enum:
                - R
                - D
              example: D
    responses:
      200:
        description: Updated transaction
        schema:
          type: object
          properties:
            id:
              type: integer
              example: 1
            description:
              type: string
              example: Updated rent
            amount:
              type: string
              example: "900.00"
            date:
              type: string
              format: date
              example: "2026-05-23"
            category_id:
              type: integer
              example: 3
            type:
              type: string
              example: D
            user_id:
              type: integer
              example: 7
    """
    payload = request.get_json(silent=True) or {}
    resolved_category_id = _resolve_category_id(payload)
    transaction = UpdateTransactionUseCase(
        _transaction_repository(),
        _category_repository(),
    ).execute(
        transaction_id=transaction_id,
        user_id=_user_id(),
        description=payload.get("description"),
        amount=payload.get("amount"),
      date=payload.get("date"),
        category_id=int(resolved_category_id) if resolved_category_id is not None else None,
        transaction_type=payload.get("type"),
    )
    return transaction.to_dict(), 200


@transactions_blueprint.delete("/<int:transaction_id>")
@jwt_required()
def delete_transaction(transaction_id: int):
    """Delete a transaction.
    ---
    tags:
      - Transactions
    security:
      - Bearer: []
    parameters:
      - name: transaction_id
        in: path
        type: integer
        required: true
        description: Transaction identifier.
    responses:
      204:
        description: Transaction deleted
    """
    DeleteTransactionUseCase(_transaction_repository()).execute(
        transaction_id=transaction_id,
        user_id=_user_id(),
    )
    return "", 204
