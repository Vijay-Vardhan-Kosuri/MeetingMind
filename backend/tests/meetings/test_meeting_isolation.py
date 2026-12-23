import pytest
from django.utils import timezone

from apps.meetings.models import Meeting


@pytest.mark.django_db
def test_meeting_cross_org_id_manipulation_blocked(api_client, create_user, org_setup):
    owner, org, ws = org_setup
    meeting = Meeting.objects.create(
        organization=org, workspace=ws, organizer=owner, title="Secret Exec", scheduled_start=timezone.now()
    )
    outsider = create_user(email="outsider_m@other.test")
    api_client.force_authenticate(user=outsider)
    assert api_client.get(f"/api/v1/meetings/{meeting.id}/").status_code == 404
    assert api_client.delete(f"/api/v1/meetings/{meeting.id}/").status_code == 404
