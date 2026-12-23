import pytest

from apps.rbac.services import RBACService


@pytest.mark.django_db
def test_team_lead_can_assign_tasks_but_cannot_manage_org(create_user, org_setup):
    _, org, ws = org_setup
    lead = create_user(email="lead@acme.test")
    RBACService.assign_role(lead, "team_lead", organization_id=org.id, workspace_id=ws.id)
    assert RBACService.has_permission(lead, "task.assign", organization_id=org.id, workspace_id=ws.id)
    assert not RBACService.has_permission(lead, "organization.manage", organization_id=org.id)
