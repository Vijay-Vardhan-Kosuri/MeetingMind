import pytest
from django.utils import timezone

from apps.scheduling.models import CalendarEvent


@pytest.mark.django_db
def test_calendar_event_creation_and_listing(api_client, org_setup):
    owner, org, ws = org_setup
    api_client.force_authenticate(user=owner)
    resp = api_client.post(
        "/api/v1/calendar/events/",
        {
            "organization": str(org.id),
            "workspace": str(ws.id),
            "title": "Team Reminder",
            "event_type": "reminder",
            "start_time": timezone.now().isoformat(),
            "timezone": "America/New_York",
        },
        format="json",
    )
    assert resp.status_code == 201
    assert CalendarEvent.objects.filter(title="Team Reminder").exists()
