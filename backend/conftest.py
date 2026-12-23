import pytest
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient

from apps.organizations.models import Organization, OrganizationMembership
from apps.rbac.services import RBACService
from apps.workspaces.models import Workspace, WorkspaceMembership

User = get_user_model()


@pytest.fixture(autouse=True)
def seed_rbac_permissions(db):
    RBACService.seed_defaults()


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def create_user(db):
    def _create(email="user@meetingmind.test", password="StrongPassword123!", **kwargs):
        return User.objects.create_user(email=email, password=password, **kwargs)

    return _create


@pytest.fixture
def auth_client(api_client, create_user):
    user = create_user()
    api_client.force_authenticate(user=user)
    return api_client, user


@pytest.fixture
def org_setup(create_user):
    owner = create_user(email="owner@acme.test", first_name="Org", last_name="Owner")
    org = Organization.objects.create(name="Acme Corp", slug="acme-corp", owner=owner)
    OrganizationMembership.objects.create(
        organization=org, user=owner, role_slug="organization_admin", is_active=True
    )
    RBACService.assign_role(owner, "organization_admin", organization_id=org.id, actor=owner)

    ws = Workspace.objects.create(
        organization=org, name="Engineering", slug="engineering", created_by=owner
    )
    WorkspaceMembership.objects.create(
        workspace=ws, user=owner, role_slug="workspace_admin", is_active=True, added_by=owner
    )
    RBACService.assign_role(
        owner, "workspace_admin", organization_id=org.id, workspace_id=ws.id, actor=owner
    )
    return owner, org, ws
