import pytest
from django.utils import timezone

from apps.meetings.models import Meeting
from apps.transcription.models import Transcription


@pytest.mark.django_db
def test_transcription_versions_endpoint(api_client, org_setup):
    owner, org, ws = org_setup
    meeting = Meeting.objects.create(
        organization=org, workspace=ws, organizer=owner, title="Versions", scheduled_start=timezone.now()
    )
    Transcription.objects.create(meeting=meeting, version=1, is_current=False, full_text="v1")
    t2 = Transcription.objects.create(meeting=meeting, version=2, is_current=True, full_text="v2")
    api_client.force_authenticate(user=owner)
    resp = api_client.get(f"/api/v1/transcriptions/{t2.id}/versions/")
    assert resp.status_code == 200
    assert len(resp.data) == 2
