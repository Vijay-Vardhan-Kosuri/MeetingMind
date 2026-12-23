import pytest


@pytest.mark.django_db
def test_logout_blacklists_refresh_token(api_client, create_user):
    create_user(email="logout@example.com", password="StrongPassword123!")
    login = api_client.post(
        "/api/v1/auth/login/",
        {"email": "logout@example.com", "password": "StrongPassword123!"},
        format="json",
    )
    access = login.data["access"]
    refresh = login.data["refresh"]
    api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {access}")
    out = api_client.post("/api/v1/auth/logout/", {"refresh": refresh}, format="json")
    assert out.status_code == 200
    ref = api_client.post("/api/v1/auth/token/refresh/", {"refresh": refresh}, format="json")
    assert ref.status_code == 401
