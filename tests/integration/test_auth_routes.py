from __future__ import annotations


def test_register_and_login_flow(client, user_payload: dict) -> None:
    register_response = client.post("/auth/register", json=user_payload)

    assert register_response.status_code == 201
    register_body = register_response.get_json()
    assert register_body["name"] == user_payload["name"]
    assert register_body["email"] == user_payload["email"]

    duplicate_response = client.post("/auth/register", json=user_payload)
    assert duplicate_response.status_code == 409

    login_response = client.post(
        "/auth/login",
        json={
            "email": user_payload["email"],
            "password": user_payload["password"],
        },
    )

    assert login_response.status_code == 200
    login_body = login_response.get_json()
    assert login_body["access_token"]
    assert login_body["refresh_token"]
    assert login_body["user"]["email"] == user_payload["email"]


def test_refresh_returns_new_access_token(client, user_payload: dict) -> None:
    client.post("/auth/register", json=user_payload)
    login_response = client.post(
        "/auth/login",
        json={
            "email": user_payload["email"],
            "password": user_payload["password"],
        },
    )
    refresh_token = login_response.get_json()["refresh_token"]

    refresh_response = client.post(
        "/auth/refresh",
        headers={"Authorization": f"Bearer {refresh_token}"},
    )

    assert refresh_response.status_code == 200
    assert refresh_response.get_json()["access_token"]


def test_login_preflight_includes_cors_headers(client) -> None:
    response = client.options(
        "/auth/login",
        headers={
            "Origin": "http://localhost:4200",
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "content-type",
        },
    )

    assert response.status_code == 200
    assert response.headers["Access-Control-Allow-Origin"] == "http://localhost:4200"
    assert "Content-Type" in response.headers["Access-Control-Allow-Headers"]
    assert "POST" in response.headers["Access-Control-Allow-Methods"]
