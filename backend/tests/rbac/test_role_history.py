import pytest

from apps.rbac.models import RoleAssignmentHistory
from apps.rbac.services import RBACService


@pytest.mark.django_db
def test_role_assignment_history_records_grants_and_revocations(create_user, org_setup):
    owner, org, ws = org_setup
    user = create_user(email="hist@acme.test")
    RBACService.assign_role(user, "team_lead", organization_id=org.id, workspace_id=ws.id, actor=owner)
    RBACService.revoke_role(user, "team_lead", organization_id=org.id, workspace_id=ws.id, actor=owner)
    actions = list(
        RoleAssignmentHistory.objects.filter(user=user).values_list("action", flat=True)
    )
    assert "assigned" in actions
    assert "revoked" in actions
