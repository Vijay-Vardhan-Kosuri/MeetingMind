from unittest.mock import patch

import pytest
from django.utils import timezone

from apps.meetings.models import Meeting
from apps.transcription.models import Transcription


@pytest.mark.django_db
def test_ai_summary_generation_with_mocked_llm(api_client, org_setup):
    owner, org, ws = org_setup
    meeting = Meeting.objects.create(
        organization=org,
        workspace=ws,
        organizer=owner,
        title="Summary Test",
        scheduled_start=timezone.now(),
    )
    Transcription.objects.create(
        meeting=meeting, version=1, is_current=True, full_text="We decided to launch v1 on Friday."
    )
    mock_payload = {
        "executive_summary": "Team agreed to launch v1 on Friday.",
        "detailed_summary": "Full review of launch readiness.",
        "key_points": ["Launch v1 on Friday"],
        "topics": ["Release"],
        "keywords": ["launch", "v1"],
        "problems_discussed": [],
        "suggestions": [],
        "unresolved_questions": [],
        "highlights": ["Go-live approved"],
        "conclusions": "Proceed with Friday release.",
        "sentiment": "positive",
        "decisions": [{"title": "Launch v1 on Friday", "description": "Approved", "decision_owner": "Owner"}],
    }
    api_client.force_authenticate(user=owner)
    with patch("apps.integrations.llm.LLMAdapter.complete_json", return_value=mock_payload):
        resp = api_client.post(
            "/api/v1/summaries/generate/",
            {"meeting": str(meeting.id), "summary_length": "medium"},
            format="json",
        )
    assert resp.status_code == 201
    assert resp.data["executive_summary"] == "Team agreed to launch v1 on Friday."
    assert len(resp.data["decisions"]) == 1
