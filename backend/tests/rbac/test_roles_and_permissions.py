import pytest

from apps.rbac.models import Role
from apps.rbac.services import RBACService


@pytest.mark.django_db
def test_all_eight_system_roles_seeded():
    expected = {
        "super_admin",
        "organization_admin",
        "workspace_admin",
        "meeting_manager",
        "team_lead",
        "member",
        "viewer",
        "auditor",
    }
    slugs = set(Role.objects.filter(is_system_role=True).values_list("slug", flat=True))
    assert expected.issubset(slugs)


@pytest.mark.django_db
def test_viewer_cannot_perform_write_permissions(create_user, org_setup):
    _, org, ws = org_setup
    viewer = create_user(email="viewer@acme.test")
    RBACService.assign_role(viewer, "viewer", organization_id=org.id, workspace_id=ws.id)
    assert RBACService.has_permission(viewer, "meeting.view", organization_id=org.id, workspace_id=ws.id)
    assert not RBACService.has_permission(viewer, "meeting.create", organization_id=org.id, workspace_id=ws.id)
    assert not RBACService.has_permission(viewer, "task.delete", organization_id=org.id, workspace_id=ws.id)
