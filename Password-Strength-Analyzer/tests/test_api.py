"""Integration tests for the Flask HTTP layer."""

import pytest

from app import create_app


@pytest.fixture()
def client():
    app = create_app()
    app.config.update(TESTING=True)
    with app.test_client() as test_client:
        yield test_client


def test_index_page_loads(client):
    response = client.get("/")
    assert response.status_code == 200


def test_health_check(client):
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.get_json() == {"status": "ok"}


def test_analyze_returns_report(client):
    response = client.post("/api/analyze", json={"password": "Abcdef1!gh"})
    assert response.status_code == 200
    body = response.get_json()
    assert "strength" in body
    assert "score" in body
    assert "recommendations" in body


def test_analyze_rejects_non_string_password(client):
    response = client.post("/api/analyze", json={"password": 12345})
    assert response.status_code == 400


def test_analyze_rejects_oversized_password(client):
    response = client.post("/api/analyze", json={"password": "a" * 500})
    assert response.status_code == 400
