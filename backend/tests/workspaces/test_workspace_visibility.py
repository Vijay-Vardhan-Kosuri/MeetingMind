import pytest


@pytest.mark.django_db
def test_workspace_visibility_isolation(api_client, create_user, org_setup):
    owner, org, ws = org_setup
    org_member = create_user(email="orgonly@acme.test")
    from apps.organizations.models import OrganizationMembership

    OrganizationMembership.objects.create(organization=org, user=org_member, role_slug="member")
    api_client.force_authenticate(user=org_member)
    # ws is private by default, so org_member should not see it
    resp = api_client.get(f"/api/v1/workspaces/{ws.id}/")
    assert resp.status_code == 404
