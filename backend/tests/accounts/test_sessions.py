import pytest


@pytest.mark.django_db
def test_sessions_and_login_history(api_client, create_user):
    create_user(email="sess@example.com", password="StrongPassword123!")
    login = api_client.post(
        "/api/v1/auth/login/",
        {"email": "sess@example.com", "password": "StrongPassword123!"},
        format="json",
    )
    token = login.data["access"]
    session_id = login.data["session_id"]
    api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")

    sessions = api_client.get("/api/v1/auth/sessions/")
    assert sessions.status_code == 200
    assert len(sessions.data) == 1

    revoke = api_client.post(f"/api/v1/auth/sessions/{session_id}/revoke/")
    assert revoke.status_code == 200

    history = api_client.get("/api/v1/auth/login-history/")
    assert history.status_code == 200
    assert history.data[0]["success"] is True
