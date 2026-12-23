import pytest


@pytest.mark.django_db
def test_admin_user_deactivate_and_activate(api_client, create_user):
    admin = create_user(email="super@example.com", is_superuser=True, is_staff=True)
    target = create_user(email="target@example.com")
    api_client.force_authenticate(user=admin)

    deact = api_client.post(f"/api/v1/auth/users/{target.id}/deactivate/")
    assert deact.status_code == 200
    target.refresh_from_db()
    assert target.is_active is False

    act = api_client.post(f"/api/v1/auth/users/{target.id}/activate/")
    assert act.status_code == 200
    target.refresh_from_db()
    assert target.is_active is True
