from __future__ import annotations

import os
from datetime import timedelta

from dotenv import load_dotenv

load_dotenv()


def _as_bool(value: str | None, default: bool = False) -> bool:
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


def _as_list(value: str | None, default: list[str]) -> list[str]:
    if value is None:
        return default

    resolved = [item.strip() for item in value.split(",") if item.strip()]
    return resolved or default


class Config:
    DEBUG = False
    TESTING = False
    SECRET_KEY = os.getenv("SECRET_KEY", "development-secret")
    SQLALCHEMY_DATABASE_URI = os.getenv(
        "DATABASE_URL",
        "sqlite+pysqlite:///financial_control.db",
    )
    SQLALCHEMY_ECHO = _as_bool(os.getenv("SQLALCHEMY_ECHO"), False)
    JWT_SECRET_KEY = os.getenv(
        "JWT_SECRET_KEY",
        "development-jwt-secret-key-with-32-bytes",
    )
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(
        seconds=int(os.getenv("JWT_ACCESS_TOKEN_EXPIRES", "3600"))
    )
    JWT_REFRESH_TOKEN_EXPIRES = timedelta(
        seconds=int(os.getenv("JWT_REFRESH_TOKEN_EXPIRES", "604800"))
    )
    AUTO_CREATE_DATABASE = _as_bool(os.getenv("AUTO_CREATE_DATABASE"), False)
    CORS_ALLOWED_ORIGINS = _as_list(
        os.getenv("CORS_ALLOWED_ORIGINS"),
        ["http://localhost:4200", "http://127.0.0.1:4200"],
    )
    CORS_ALLOWED_HEADERS = ["Authorization", "Content-Type", "Accept"]
    CORS_ALLOWED_METHODS = ["GET", "POST", "PUT", "DELETE", "OPTIONS"]
    SWAGGER = {
        "title": "Financial Control API",
        "uiversion": 3,
    }


class DevelopmentConfig(Config):
    DEBUG = True
    AUTO_CREATE_DATABASE = _as_bool(os.getenv("AUTO_CREATE_DATABASE"), True)


class TestingConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = os.getenv(
        "TEST_DATABASE_URL",
        "sqlite+pysqlite:///test_financial_control.db",
    )
    AUTO_CREATE_DATABASE = True


class ProductionConfig(Config):
    pass


CONFIG_MAP = {
    "development": DevelopmentConfig,
    "testing": TestingConfig,
    "production": ProductionConfig,
}


def get_config(config_name: str | None = None) -> type[Config]:
    resolved_name = (config_name or os.getenv("FLASK_ENV") or "development").lower()
    return CONFIG_MAP.get(resolved_name, DevelopmentConfig)
