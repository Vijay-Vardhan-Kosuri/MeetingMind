from unittest.mock import patch

import pytest
from django.utils import timezone

from apps.meetings.models import Meeting
from apps.transcription.models import Transcription


@pytest.mark.django_db
def test_action_item_extraction_requires_review_before_assignment(api_client, org_setup):
    owner, org, ws = org_setup
    meeting = Meeting.objects.create(
        organization=org,
        workspace=ws,
        organizer=owner,
        title="Action Item Test",
        scheduled_start=timezone.now(),
    )
    Transcription.objects.create(
        meeting=meeting, version=1, is_current=True, full_text="Alex should prepare the release notes."
    )
    mock_items = {
        "action_items": [
            {
                "title": "Prepare release notes",
                "description": "Draft notes for v1",
                "mentioned_assignee_name": "Alex",
                "is_owner_uncertain": True,
                "priority": "high",
                "suggested_deadline": "2026-12-30",
                "source_quote": "Alex should prepare the release notes.",
                "confidence": 0.88,
            }
        ]
    }
    api_client.force_authenticate(user=owner)
    with patch("apps.integrations.llm.LLMAdapter.complete_json", return_value=mock_items):
        ext = api_client.post(
            "/api/v1/action-items/extract/", {"meeting": str(meeting.id)}, format="json"
        )
    assert ext.status_code == 201
    item = ext.data[0]
    assert item["confirmed_assignee"] is None
    assert item["is_owner_uncertain"] is True
    assert item["review_status"] == "pending_review"

    approve = api_client.post(
        f"/api/v1/action-items/{item['id']}/approve/",
        {"confirmed_assignee": str(owner.id), "create_task": True},
        format="json",
    )
    assert approve.status_code == 200
    assert approve.data["review_status"] == "converted"
    assert approve.data["linked_task_id"] is not None
