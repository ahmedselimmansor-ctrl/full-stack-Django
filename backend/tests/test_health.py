import pytest

pytestmark = pytest.mark.django_db


def test_health_endpoint(api_client):
    resp = api_client.get("/health/")
    assert resp.status_code == 200
    assert "working" in resp.content.decode()


def test_metrics_endpoint(api_client):
    resp = api_client.get("/metrics")
    assert resp.status_code == 200
    assert b"django_http_requests" in resp.content
