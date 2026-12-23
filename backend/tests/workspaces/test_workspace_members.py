import pytest


@pytest.mark.django_db
def test_workspace_creation_and_member_management(api_client, create_user, org_setup):
    owner, org, ws = org_setup
    member = create_user(email="ws_member@acme.test")
    from apps.organizations.models import OrganizationMembership

    OrganizationMembership.objects.create(organization=org, user=member, role_slug="member")

    api_client.force_authenticate(user=owner)
    add_resp = api_client.post(
        f"/api/v1/workspaces/{ws.id}/members/",
        {"user_id": str(member.id), "role_slug": "member"},
        format="json",
    )
    assert add_resp.status_code == 201

    rm_resp = api_client.delete(f"/api/v1/workspaces/{ws.id}/members/{member.id}/")
    assert rm_resp.status_code == 204
