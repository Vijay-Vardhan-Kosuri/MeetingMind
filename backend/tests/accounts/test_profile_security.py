import pytest


@pytest.mark.django_db
def test_profile_update_ignores_readonly_fields(auth_client):
    client, user = auth_client
    resp = client.patch(
        "/api/v1/auth/profile/",
        {"first_name": "Updated", "is_superuser": True, "is_staff": True},
        format="json",
    )
    assert resp.status_code == 200
    user.refresh_from_db()
    assert user.first_name == "Updated"
    assert user.is_superuser is False
