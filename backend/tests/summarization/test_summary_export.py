import pytest
from django.utils import timezone

from apps.meetings.models import Meeting
from apps.summarization.models import SummaryVersion


@pytest.mark.django_db
def test_summary_export_markdown(api_client, org_setup):
    owner, org, ws = org_setup
    meeting = Meeting.objects.create(
        organization=org, workspace=ws, organizer=owner, title="Summary Export", scheduled_start=timezone.now()
    )
    s = SummaryVersion.objects.create(
        meeting=meeting, version=1, is_current=True, executive_summary="Key outcome"
    )
    api_client.force_authenticate(user=owner)
    resp = api_client.get(f"/api/v1/summaries/{s.id}/export/")
    assert resp.status_code == 200
    assert b"Key outcome" in resp.content
