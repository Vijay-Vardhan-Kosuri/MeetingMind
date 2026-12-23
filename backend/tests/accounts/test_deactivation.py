import pytest


@pytest.mark.django_db
def test_deactivated_user_cannot_login_or_access(api_client, create_user):
    user = create_user(email="deactivated@example.com", password="StrongPassword123!")
    user.deactivate()
    resp = api_client.post(
        "/api/v1/auth/login/",
        {"email": "deactivated@example.com", "password": "StrongPassword123!"},
        format="json",
    )
    assert resp.status_code == 401
