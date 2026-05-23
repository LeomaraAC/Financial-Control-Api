from __future__ import annotations


def test_category_crud_flow(client, auth_context: dict) -> None:
    headers = auth_context["headers"]

    create_response = client.post(
        "/categories/",
        json={"description": "Food"},
        headers=headers,
    )
    assert create_response.status_code == 201
    category_id = create_response.get_json()["id"]

    list_response = client.get("/categories/", headers=headers)
    assert list_response.status_code == 200
    assert len(list_response.get_json()["items"]) == 1

    update_response = client.put(
        f"/categories/{category_id}",
        json={"description": "Groceries"},
        headers=headers,
    )
    assert update_response.status_code == 200
    assert update_response.get_json()["description"] == "Groceries"

    delete_response = client.delete(f"/categories/{category_id}", headers=headers)
    assert delete_response.status_code == 204


def test_category_delete_is_blocked_when_transactions_exist(client, auth_context: dict) -> None:
    headers = auth_context["headers"]

    category_response = client.post(
        "/categories/",
        json={"description": "Salary"},
        headers=headers,
    )
    category_id = category_response.get_json()["id"]

    transaction_response = client.post(
        "/transactions/",
        json={
            "description": "May salary",
            "amount": "1000.00",
            "date": "2026-05-22",
            "category_id": category_id,
            "type": "R",
        },
        headers=headers,
    )
    assert transaction_response.status_code == 201

    delete_response = client.delete(f"/categories/{category_id}", headers=headers)
    assert delete_response.status_code == 409
