import pytest


@pytest.mark.django_db
def test_auditor_cannot_modify_resources(api_client, create_user, org_setup):
    _, org, ws = org_setup
    auditor = create_user(email="auditor@acme.test")
    from apps.organizations.models import OrganizationMembership
    from apps.rbac.services import RBACService

    OrganizationMembership.objects.create(organization=org, user=auditor, role_slug="auditor")
    RBACService.assign_role(auditor, "auditor", organization_id=org.id)

    api_client.force_authenticate(user=auditor)
    audit_resp = api_client.get("/api/v1/audit/logs/")
    assert audit_resp.status_code == 200

    create_ws = api_client.post(
        "/api/v1/workspaces/",
        {"organization": str(org.id), "name": "Blocked WS"},
        format="json",
    )
    assert create_ws.status_code == 403
