import pytest
from django.utils import timezone

from apps.meetings.models import Meeting
from apps.transcription.models import Transcription, TranscriptSegment


@pytest.mark.django_db
def test_transcription_edit_preserves_version_history(api_client, org_setup):
    owner, org, ws = org_setup
    meeting = Meeting.objects.create(
        organization=org,
        workspace=ws,
        organizer=owner,
        title="Transcript Versioning",
        scheduled_start=timezone.now(),
    )
    t1 = Transcription.objects.create(
        meeting=meeting, version=1, is_current=True, full_text="Hello world"
    )
    TranscriptSegment.objects.create(
        transcription=t1, speaker_label="Speaker 1", sequence_number=0, start_time=0.0, end_time=2.0, text="Hello world"
    )
    api_client.force_authenticate(user=owner)
    edit_resp = api_client.post(
        f"/api/v1/transcriptions/{t1.id}/edit/",
        {
            "edit_note": "Fixed greeting",
            "segments": [
                {
                    "speaker_label": "Speaker 1",
                    "start_time": 0.0,
                    "end_time": 2.0,
                    "text": "Hello MeetingMind team",
                }
            ],
        },
        format="json",
    )
    assert edit_resp.status_code == 201
    assert edit_resp.data["version"] == 2
    t1.refresh_from_db()
    assert t1.is_current is False
    assert t1.full_text == "Hello world"
