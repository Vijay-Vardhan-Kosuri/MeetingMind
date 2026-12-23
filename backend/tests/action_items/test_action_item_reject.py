import pytest
from django.utils import timezone

from apps.action_items.models import ActionItem
from apps.meetings.models import Meeting


@pytest.mark.django_db
def test_action_item_reject_workflow(api_client, org_setup):
    owner, org, ws = org_setup
    meeting = Meeting.objects.create(
        organization=org, workspace=ws, organizer=owner, title="Reject AI", scheduled_start=timezone.now()
    )
    item = ActionItem.objects.create(meeting=meeting, title="False positive task")
    api_client.force_authenticate(user=owner)
    resp = api_client.post(f"/api/v1/action-items/{item.id}/reject/")
    assert resp.status_code == 200
    assert resp.data["review_status"] == "rejected"
