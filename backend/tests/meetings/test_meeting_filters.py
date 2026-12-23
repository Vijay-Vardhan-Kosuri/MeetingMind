import pytest
from django.utils import timezone

from apps.meetings.models import Meeting


@pytest.mark.django_db
def test_meeting_filtering_by_status_and_type(api_client, org_setup):
    owner, org, ws = org_setup
    Meeting.objects.create(
        organization=org, workspace=ws, organizer=owner, title="Standup", meeting_type="standup", status="scheduled", scheduled_start=timezone.now()
    )
    Meeting.objects.create(
        organization=org, workspace=ws, organizer=owner, title="Exec", meeting_type="executive", status="archived", scheduled_start=timezone.now()
    )
    api_client.force_authenticate(user=owner)
    res = api_client.get("/api/v1/meetings/?meeting_type=standup&status=scheduled")
    assert res.status_code == 200
    assert res.data["count"] == 1
    assert res.data["results"][0]["title"] == "Standup"
