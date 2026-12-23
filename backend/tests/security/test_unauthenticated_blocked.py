import pytest


@pytest.mark.django_db
def test_unauthenticated_requests_return_401(api_client):
    for url in [
        "/api/v1/organizations/",
        "/api/v1/workspaces/",
        "/api/v1/meetings/",
        "/api/v1/tasks/",
        "/api/v1/notifications/",
        "/api/v1/audit/logs/",
    ]:
        assert api_client.get(url).status_code == 401
