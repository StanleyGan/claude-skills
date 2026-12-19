from fastapi.testclient import TestClient


def test_healthz(client: TestClient) -> None:
    response = client.get("/healthz")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_get_item(client: TestClient) -> None:
    assert client.get("/v1/items/1").json() == {"id": 1, "name": "first item"}


def test_missing_item_returns_error_shape(client: TestClient) -> None:
    response = client.get("/v1/items/999")
    assert response.status_code == 404
    assert response.json() == {"error": {"code": "not_found", "message": "Item 999 not found"}}


def test_validation_error_is_422(client: TestClient) -> None:
    assert client.get("/v1/items/not-a-number").status_code == 422
