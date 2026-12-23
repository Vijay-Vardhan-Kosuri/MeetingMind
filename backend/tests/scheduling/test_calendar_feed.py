import pytest
from django.utils import timezone

from apps.meetings.models import Meeting
from apps.tasks.models import Task


@pytest.mark.django_db
def test_unified_calendar_feed_and_reschedule(api_client, org_setup):
    owner, org, ws = org_setup
    meeting = Meeting.objects.create(
        organization=org,
        workspace=ws,
        organizer=owner,
        title="Calendar Sync",
        scheduled_start=timezone.now(),
    )
    Task.objects.create(
        organization=org,
        workspace=ws,
        created_by=owner,
        title="Submit Report",
        due_date=timezone.localdate(),
    )
    api_client.force_authenticate(user=owner)
    feed = api_client.get("/api/v1/calendar/feed/")
    assert feed.status_code == 200
    types = {item["type"] for item in feed.data}
    assert "meeting" in types
    assert "task_deadline" in types

    new_time = (timezone.now() + timezone.timedelta(days=2)).isoformat()
    resched = api_client.post(
        "/api/v1/calendar/events/reschedule_meeting/",
        {"meeting_id": str(meeting.id), "scheduled_start": new_time},
        format="json",
    )
    assert resched.status_code == 200
