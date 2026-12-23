import pytest


@pytest.mark.django_db
def test_report_export_denied_for_member_without_export_permission(api_client, create_user, org_setup):
    _, org, ws = org_setup
    member = create_user(email="noexport@acme.test")
    from apps.rbac.services import RBACService

    RBACService.assign_role(member, "member", organization_id=org.id, workspace_id=ws.id)
    api_client.force_authenticate(user=member)
    resp = api_client.post(
        "/api/v1/reports/",
        {"organization": str(org.id), "report_type": "tasks", "export_format": "csv"},
        format="json",
    )
    assert resp.status_code == 403
