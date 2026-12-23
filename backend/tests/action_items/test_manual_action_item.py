import pytest
from django.utils import timezone

from apps.action_items.models import ActionItem
from apps.meetings.models import Meeting


@pytest.mark.django_db
def test_manual_action_item_creation(api_client, org_setup):
    owner, org, ws = org_setup
    meeting = Meeting.objects.create(
        organization=org, workspace=ws, organizer=owner, title="Manual AI", scheduled_start=timezone.now()
    )
    api_client.force_authenticate(user=owner)
    resp = api_client.post(
        "/api/v1/action-items/",
        {"meeting": str(meeting.id), "title": "Follow up with vendor", "priority": "high"},
        format="json",
    )
    assert resp.status_code == 201
    assert ActionItem.objects.filter(meeting=meeting).count() == 1
