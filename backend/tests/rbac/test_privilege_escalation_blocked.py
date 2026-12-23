import pytest

from apps.rbac.services import RBACService


@pytest.mark.django_db
def test_member_cannot_assign_or_change_own_role(api_client, create_user, org_setup):
    _, org, ws = org_setup
    member = create_user(email="member@acme.test")
    RBACService.assign_role(member, "member", organization_id=org.id, workspace_id=ws.id)
    api_client.force_authenticate(user=member)
    resp = api_client.post(
        "/api/v1/rbac/user-roles/",
        {
            "user_id": str(member.id),
            "role_slug": "organization_admin",
            "organization_id": str(org.id),
        },
        format="json",
    )
    assert resp.status_code == 403
