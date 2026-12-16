import pytest
from django.urls import reverse

pytestmark = pytest.mark.django_db


def test_register_returns_tokens(api_client):
    resp = api_client.post(
        "/api/auth/register/",
        {
            "email": "new@example.com",
            "username": "new",
            "password": "Unbreakable!42",
            "password2": "Unbreakable!42",
        },
    )
    assert resp.status_code == 201
    assert "access" in resp.data and "refresh" in resp.data
    assert resp.data["user"]["email"] == "new@example.com"


def test_register_password_mismatch(api_client):
    resp = api_client.post(
        "/api/auth/register/",
        {
            "email": "new2@example.com",
            "username": "new2",
            "password": "Unbreakable!42",
            "password2": "different",
        },
    )
    assert resp.status_code == 400


def test_token_login(api_client, user):
    resp = api_client.post(
        "/api/auth/token/", {"email": user.email, "password": "s3cretpass!"}
    )
    assert resp.status_code == 200
    assert "access" in resp.data


def test_me_requires_auth(api_client):
    resp = api_client.get("/api/auth/me/")
    assert resp.status_code == 401


def test_me_returns_user(auth_client, user):
    resp = auth_client.get("/api/auth/me/")
    assert resp.status_code == 200
    assert resp.data["email"] == user.email
