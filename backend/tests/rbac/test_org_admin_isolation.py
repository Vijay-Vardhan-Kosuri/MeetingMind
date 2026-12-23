import pytest

from apps.rbac.services import RBACService


@pytest.mark.django_db
def test_organization_admin_cannot_manage_unrelated_org(create_user, org_setup):
    owner, org1, _ = org_setup
    from apps.organizations.models import Organization

    other_owner = create_user(email="other_org@beta.test")
    org2 = Organization.objects.create(name="Beta", slug="beta", owner=other_owner)
    assert RBACService.has_permission(owner, "organization.manage", organization_id=org1.id)
    assert not RBACService.has_permission(owner, "organization.manage", organization_id=org2.id)
