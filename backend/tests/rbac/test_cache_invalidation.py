import pytest

from apps.rbac.services import RBACService


@pytest.mark.django_db
def test_permission_cache_invalidation_on_role_change(create_user, org_setup):
    _, org, ws = org_setup
    user = create_user(email="cache@acme.test")
    RBACService.assign_role(user, "viewer", organization_id=org.id, workspace_id=ws.id)
    assert not RBACService.has_permission(user, "meeting.create", organization_id=org.id, workspace_id=ws.id)

    RBACService.assign_role(user, "meeting_manager", organization_id=org.id, workspace_id=ws.id)
    assert RBACService.has_permission(user, "meeting.create", organization_id=org.id, workspace_id=ws.id)
