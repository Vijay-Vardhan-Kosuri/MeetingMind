import pytest
from django.utils import timezone

from apps.diarization.models import Speaker
from apps.meetings.models import Meeting
from apps.transcription.models import Transcription, TranscriptSegment


@pytest.mark.django_db
def test_speaker_timeline_endpoint(api_client, org_setup):
    owner, org, ws = org_setup
    meeting = Meeting.objects.create(
        organization=org, workspace=ws, organizer=owner, title="Timeline", scheduled_start=timezone.now()
    )
    spk = Speaker.objects.create(meeting=meeting, speaker_label="Speaker 1", display_name="Maya")
    t = Transcription.objects.create(meeting=meeting, is_current=True, full_text="Hi")
    TranscriptSegment.objects.create(transcription=t, speaker=spk, start_time=0.0, end_time=3.5, text="Hi")

    api_client.force_authenticate(user=owner)
    resp = api_client.get(f"/api/v1/diarization/speakers/timeline/?meeting={meeting.id}")
    assert resp.status_code == 200
    assert len(resp.data) == 1
    assert resp.data[0]["speaker_name"] == "Maya"
