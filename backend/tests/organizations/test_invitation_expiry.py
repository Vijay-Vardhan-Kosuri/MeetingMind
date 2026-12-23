from datetime import timedelta

import pytest
from django.utils import timezone

from apps.organizations.models import Invitation


@pytest.mark.django_db
def test_expired_invitation_cannot_be_accepted(api_client, create_user, org_setup):
    owner, org, _ = org_setup
    invitee = create_user(email="late@acme.test")
    inv = Invitation.objects.create(
        organization=org,
        email=invitee.email,
        role_slug="member",
        invited_by=owner,
        expires_at=timezone.now() - timedelta(hours=1),
    )
    api_client.force_authenticate(user=invitee)
    resp = api_client.post(
        f"/api/v1/organizations/invitations/{inv.token}/respond/",
        {"decision": "accept"},
        format="json",
    )
    assert resp.status_code == 400
    inv.refresh_from_db()
    assert inv.status == "expired"
