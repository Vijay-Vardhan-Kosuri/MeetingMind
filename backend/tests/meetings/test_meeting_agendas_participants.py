import pytest
from django.utils import timezone

from apps.meetings.models import Meeting


@pytest.mark.django_db
def test_meeting_agendas_and_participants(api_client, org_setup):
    owner, org, ws = org_setup
    meeting = Meeting.objects.create(
        organization=org, workspace=ws, organizer=owner, title="Agenda Test", scheduled_start=timezone.now()
    )
    api_client.force_authenticate(user=owner)
    ag = api_client.post(
        f"/api/v1/meetings/{meeting.id}/agendas/",
        {"title": "Budget Review", "duration_minutes": 15, "order": 1},
        format="json",
    )
    assert ag.status_code == 201
    pt = api_client.post(
        f"/api/v1/meetings/{meeting.id}/participants/",
        {"email": "guest@acme.test", "display_name": "Guest", "role": "presenter"},
        format="json",
    )
    assert pt.status_code == 201
