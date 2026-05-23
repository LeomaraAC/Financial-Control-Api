from __future__ import annotations

import os
import uuid

import pytest

from app import create_app
from src.shared.database import create_all, drop_all, remove_session


@pytest.fixture()
def app():
    database_url = os.getenv("TEST_DATABASE_URL") or os.getenv("DATABASE_URL")
    if not database_url:
        raise RuntimeError("TEST_DATABASE_URL or DATABASE_URL must be configured.")

    application = create_app(
        "testing",
        {
            "SQLALCHEMY_DATABASE_URI": database_url,
            "AUTO_CREATE_DATABASE": False,
        },
    )

    with application.app_context():
        drop_all()
        create_all()

    yield application

    with application.app_context():
        drop_all()
        remove_session()


@pytest.fixture()
def client(app):
    return app.test_client()


@pytest.fixture()
def user_payload() -> dict:
    suffix = uuid.uuid4().hex[:8]
    return {
        "name": "Test User",
        "email": f"user_{suffix}@example.com",
        "password": "secret123",
    }


@pytest.fixture()
def auth_context(client, user_payload: dict) -> dict:
    register_response = client.post("/auth/register", json=user_payload)
    assert register_response.status_code == 201

    login_response = client.post(
        "/auth/login",
        json={
            "email": user_payload["email"],
            "password": user_payload["password"],
        },
    )
    assert login_response.status_code == 200

    response_body = login_response.get_json()
    access_token = response_body["access_token"]
    refresh_token = response_body["refresh_token"]

    return {
        "user": user_payload,
        "access_token": access_token,
        "refresh_token": refresh_token,
        "headers": {"Authorization": f"Bearer {access_token}"},
    }
