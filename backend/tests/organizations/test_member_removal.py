import pytest


@pytest.mark.django_db
def test_organization_member_removal_revokes_workspace_access(api_client, create_user, org_setup):
    owner, org, ws = org_setup
    member = create_user(email="rem@acme.test")
    from apps.organizations.models import OrganizationMembership
    from apps.workspaces.models import WorkspaceMembership

    OrganizationMembership.objects.create(organization=org, user=member, role_slug="member")
    WorkspaceMembership.objects.create(workspace=ws, user=member, role_slug="member")

    api_client.force_authenticate(user=owner)
    resp = api_client.delete(f"/api/v1/organizations/{org.id}/members/{member.id}/")
    assert resp.status_code == 204
    assert not WorkspaceMembership.objects.filter(workspace=ws, user=member, is_active=True).exists()
