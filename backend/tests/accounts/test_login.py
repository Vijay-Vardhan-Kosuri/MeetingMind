import pytest


@pytest.mark.django_db
def test_login_success_and_profile(api_client, create_user):
    create_user(email="login@example.com", password="StrongPassword123!")
    resp = api_client.post(
        "/api/v1/auth/login/",
        {"email": "login@example.com", "password": "StrongPassword123!"},
        format="json",
    )
    assert resp.status_code == 200
    token = resp.data["access"]
    api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")
    prof = api_client.get("/api/v1/auth/profile/")
    assert prof.status_code == 200
    assert prof.data["email"] == "login@example.com"


@pytest.mark.django_db
def test_login_invalid_credentials(api_client, create_user):
    create_user(email="login2@example.com", password="StrongPassword123!")
    resp = api_client.post(
        "/api/v1/auth/login/",
        {"email": "login2@example.com", "password": "WrongPassword!"},
        format="json",
    )
    assert resp.status_code == 401
