import pytest

from apps.rbac.services import RBACService


@pytest.mark.django_db
def test_meeting_manager_permissions_scope(create_user, org_setup):
    _, org, ws = org_setup
    mm = create_user(email="mm@acme.test")
    RBACService.assign_role(mm, "meeting_manager", organization_id=org.id, workspace_id=ws.id)
    assert RBACService.has_permission(mm, "meeting.create", organization_id=org.id, workspace_id=ws.id)
    assert RBACService.has_permission(mm, "recording.upload", organization_id=org.id, workspace_id=ws.id)
    assert RBACService.has_permission(mm, "summary.generate", organization_id=org.id, workspace_id=ws.id)
    assert not RBACService.has_permission(mm, "system.configure", organization_id=org.id, workspace_id=ws.id)
