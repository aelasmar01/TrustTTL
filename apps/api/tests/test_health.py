from fastapi.testclient import TestClient
from trustttl.main import app


def test_health_returns_ok_with_fake_providers() -> None:
    client = TestClient(app)

    response = client.get("/health")

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert body["providers"]["database"] == "fake"
    assert body["providers"]["database_reachable"] is True

