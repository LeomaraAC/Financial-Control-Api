from __future__ import annotations


class DomainError(Exception):
    status_code = 400
    error = "DomainError"

    def __init__(self, message: str):
        super().__init__(message)
        self.message = message

    def to_dict(self) -> dict:
        return {"error": self.error, "message": self.message}


class ValidationError(DomainError):
    error = "ValidationError"


class ConflictError(DomainError):
    status_code = 409
    error = "ConflictError"


class NotFoundError(DomainError):
    status_code = 404
    error = "NotFoundError"


class AuthenticationError(DomainError):
    status_code = 401
    error = "AuthenticationError"


class UnauthorizedError(DomainError):
    status_code = 403
    error = "UnauthorizedError"


class UserAlreadyExistsError(ConflictError):
    error = "UserAlreadyExists"


class InvalidCredentialsError(AuthenticationError):
    error = "InvalidCredentials"


class CategoryNotFoundError(NotFoundError):
    error = "CategoryNotFound"


class CategoryHasTransactionsError(ConflictError):
    error = "CategoryHasTransactions"


class TransactionNotFoundError(NotFoundError):
    error = "TransactionNotFound"
