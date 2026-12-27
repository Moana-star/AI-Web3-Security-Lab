from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)
DEMO_KEY = "change-this-local-demo-key"


def test_health_is_public():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_protected_route_rejects_missing_key():
    response = client.post("/v1/analyze", json={"target": "example.test"})
    assert response.status_code == 401


def test_protected_route_accepts_demo_key():
    response = client.post("/v1/analyze", headers={"X-API-Key": DEMO_KEY}, json={"target": "example.test"})
    assert response.status_code == 200
    assert response.json()["status"] == "accepted"


def test_target_validation_rejects_spaces():
    response = client.post("/v1/analyze", headers={"X-API-Key": DEMO_KEY}, json={"target": "not a valid target"})
    assert response.status_code == 422
