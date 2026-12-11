import pytest
from fastapi.testclient import TestClient

from app.main import create_app


@pytest.fixture
def client(tmp_path):
    application = create_app(str(tmp_path / "test.db"))
    with TestClient(application) as test_client:
        yield test_client


def valid_payload():
    return {
        "student_name": "Harsha",
        "scores": {
            "technical": 25,
            "communication": 20,
            "problem_solving": 25,
            "presentation": 20,
        },
    }


def test_health_check(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_get_rubric(client):
    response = client.get("/api/v1/rubric")
    assert response.status_code == 200
    assert response.json()["max_total_score"] == 100


def test_create_submission_and_calculate_total(client):
    response = client.post("/api/v1/submissions", json=valid_payload())
    assert response.status_code == 201
    body = response.json()
    assert body["total_score"] == 90
    assert body["max_score"] == 100
    assert body["percentage"] == 90.0
    assert body["status"] == "success"


def test_reject_score_above_maximum(client):
    payload = valid_payload()
    payload["scores"]["technical"] = 26
    response = client.post("/api/v1/submissions", json=payload)
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "VALIDATION_ERROR"


def test_reject_negative_score(client):
    payload = valid_payload()
    payload["scores"]["technical"] = -1
    response = client.post("/api/v1/submissions", json=payload)
    assert response.status_code == 422


def test_reject_missing_criterion(client):
    payload = valid_payload()
    del payload["scores"]["presentation"]
    response = client.post("/api/v1/submissions", json=payload)
    assert response.status_code == 422


def test_reject_unknown_criterion(client):
    payload = valid_payload()
    payload["scores"]["attendance"] = 10
    response = client.post("/api/v1/submissions", json=payload)
    assert response.status_code == 422


def test_retrieve_saved_submission(client):
    created = client.post("/api/v1/submissions", json=valid_payload()).json()
    response = client.get(f"/api/v1/submissions/{created['id']}")
    assert response.status_code == 200
    assert response.json()["id"] == created["id"]
    assert response.json()["total_score"] == 90


def test_missing_submission_returns_404(client):
    response = client.get("/api/v1/submissions/9999")
    assert response.status_code == 404
