import pytest


@pytest.mark.django_db
def test_cross_organization_isolation(api_client, create_user, org_setup):
    _, org, _ = org_setup
    outsider = create_user(email="outsider@other.test")
    api_client.force_authenticate(user=outsider)
    resp = api_client.get(f"/api/v1/organizations/{org.id}/")
    assert resp.status_code == 404
