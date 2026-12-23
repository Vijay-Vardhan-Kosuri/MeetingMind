import pytest


@pytest.mark.django_db
def test_custom_role_creation_and_permission_assignment(api_client, create_user, org_setup):
    owner, org, _ = org_setup
    api_client.force_authenticate(user=owner)
    resp = api_client.post(
        "/api/v1/rbac/roles/",
        {
            "name": "Compliance Reviewer",
            "slug": "compliance-reviewer",
            "scope": "organization",
            "organization_id": str(org.id),
            "permission_codes": ["meeting.view", "audit.view"],
        },
        format="json",
    )
    assert resp.status_code == 201
    codes = {p["code"] for p in resp.data["permissions"]}
    assert codes == {"meeting.view", "audit.view"}
