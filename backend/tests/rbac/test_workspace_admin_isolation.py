import pytest

from apps.rbac.services import RBACService


@pytest.mark.django_db
def test_workspace_admin_cannot_manage_other_workspace(create_user, org_setup):
    owner, org, ws1 = org_setup
    from apps.workspaces.models import Workspace

    ws2 = Workspace.objects.create(organization=org, name="Other WS", slug="other-ws", created_by=owner)
    ws_admin = create_user(email="wsadmin@acme.test")
    RBACService.assign_role(ws_admin, "workspace_admin", organization_id=org.id, workspace_id=ws1.id)
    assert RBACService.has_permission(ws_admin, "workspace.manage", organization_id=org.id, workspace_id=ws1.id)
    assert not RBACService.has_permission(ws_admin, "workspace.manage", organization_id=org.id, workspace_id=ws2.id)
