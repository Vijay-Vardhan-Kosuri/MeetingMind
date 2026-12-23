import pytest
from django.utils import timezone

from apps.meetings.models import Meeting
from apps.summarization.models import SummaryVersion


@pytest.mark.django_db
def test_summary_manual_edit_creates_new_version(api_client, org_setup):
    owner, org, ws = org_setup
    meeting = Meeting.objects.create(
        organization=org, workspace=ws, organizer=owner, title="Sum Edit", scheduled_start=timezone.now()
    )
    s1 = SummaryVersion.objects.create(
        meeting=meeting, version=1, is_current=True, executive_summary="Initial"
    )
    api_client.force_authenticate(user=owner)
    upd = api_client.put(
        f"/api/v1/summaries/{s1.id}/",
        {"executive_summary": "Refined executive summary"},
        format="json",
    )
    assert upd.status_code == 200
    assert upd.data["version"] == 2
    s1.refresh_from_db()
    assert s1.is_current is False
