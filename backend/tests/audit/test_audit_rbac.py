import pytest


@pytest.mark.django_db
def test_viewer_cannot_access_audit_logs(api_client, create_user, org_setup):
    _, org, ws = org_setup
    viewer = create_user(email="v_audit@acme.test")
    from apps.rbac.services import RBACService

    RBACService.assign_role(viewer, "viewer", organization_id=org.id, workspace_id=ws.id)
    api_client.force_authenticate(user=viewer)
    resp = api_client.get("/api/v1/audit/logs/")
    assert resp.status_code == 403
