import pytest
from django.utils import timezone

from apps.meetings.models import Meeting
from apps.transcription.models import Transcription


@pytest.mark.django_db
def test_transcription_export_txt(api_client, org_setup):
    owner, org, ws = org_setup
    meeting = Meeting.objects.create(
        organization=org, workspace=ws, organizer=owner, title="Export", scheduled_start=timezone.now()
    )
    t = Transcription.objects.create(meeting=meeting, version=1, is_current=True, full_text="Hello world")
    api_client.force_authenticate(user=owner)
    resp = api_client.get(f"/api/v1/transcriptions/{t.id}/export/?export_format=txt")
    assert resp.status_code == 200
    assert b"Hello world" in resp.content
