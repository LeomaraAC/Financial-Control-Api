from __future__ import annotations


def test_transaction_crud_and_filters_flow(client, auth_context: dict) -> None:
    headers = auth_context["headers"]

    category_response = client.post(
        "/categories/",
        json={"description": "Housing"},
        headers=headers,
    )
    assert category_response.status_code == 201
    category_id = category_response.get_json()["id"]

    create_response = client.post(
        "/transactions/",
        json={
            "description": "Rent",
            "amount": "850.00",
            "date": "2026-05-22",
            "categorie_id": category_id,
            "type": "D",
        },
        headers=headers,
    )
    assert create_response.status_code == 201
    assert create_response.get_json()["date"] == "2026-05-22"
    transaction_id = create_response.get_json()["id"]

    get_response = client.get(f"/transactions/{transaction_id}", headers=headers)
    assert get_response.status_code == 200
    assert get_response.get_json()["description"] == "Rent"
    assert get_response.get_json()["date"] == "2026-05-22"

    list_response = client.get(
        f"/transactions/?type=D&category_id={category_id}",
        headers=headers,
    )
    assert list_response.status_code == 200
    assert len(list_response.get_json()["items"]) == 1
    assert list_response.get_json()["items"][0]["date"] == "2026-05-22"

    update_response = client.put(
        f"/transactions/{transaction_id}",
        json={
            "description": "Updated rent",
            "amount": "900.00",
            "date": "2026-05-23",
            "type": "D",
        },
        headers=headers,
    )
    assert update_response.status_code == 200
    update_body = update_response.get_json()
    assert update_body["description"] == "Updated rent"
    assert update_body["amount"] == "900.00"
    assert update_body["date"] == "2026-05-23"

    delete_response = client.delete(f"/transactions/{transaction_id}", headers=headers)
    assert delete_response.status_code == 204
