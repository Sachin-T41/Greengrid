import pytest

from app import app


@pytest.fixture()
def client():
    app.config.update(TESTING=True)
    with app.test_client() as test_client:
        yield test_client


def test_home_page(client):
    response = client.get("/")
    assert response.status_code == 200
    assert b"GreenGrid" in response.data


def test_facilities_api(client):
    response = client.get("/api/facilities")
    assert response.status_code == 200

    payload = response.get_json()
    assert payload["summary"]["total_facilities"] == 3
    assert len(payload["facilities"]) == 3
    assert payload["version"]


def test_health_endpoint(client, monkeypatch):
    monkeypatch.setenv("SIMULATE_FAILURE", "false")
    response = client.get("/health")

    assert response.status_code == 200
    assert response.get_json()["status"] == "healthy"


def test_health_can_simulate_failure(client, monkeypatch):
    monkeypatch.setenv("SIMULATE_FAILURE", "true")
    response = client.get("/health")

    assert response.status_code == 503
    assert response.get_json()["status"] == "unhealthy"


def test_metrics_endpoint(client):
    client.get("/")
    response = client.get("/metrics")

    assert response.status_code == 200
    assert "flask_http_request_total" in response.text
    assert "text/plain" in response.content_type
