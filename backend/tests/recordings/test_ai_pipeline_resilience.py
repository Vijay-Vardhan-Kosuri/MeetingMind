from unittest.mock import patch

import pytest
from django.utils import timezone

from apps.meetings.models import Meeting
from apps.recordings.models import AudioProcessingJob, MeetingRecording
from apps.recordings.tasks import run_meeting_ai_pipeline_task


@pytest.mark.django_db
def test_ai_pipeline_task_handles_diarization_failure_gracefully(org_setup, settings, tmp_path):
    settings.MEDIA_ROOT = tmp_path
    owner, org, ws = org_setup
    meeting = Meeting.objects.create(
        organization=org, workspace=ws, organizer=owner, title="Pipeline", scheduled_start=timezone.now()
    )
    rec_path = tmp_path / "test.mp3"
    rec_path.write_bytes(b"fake-audio")
    rec = MeetingRecording.objects.create(
        meeting=meeting, uploaded_by=owner, file_name="test.mp3", file_path="test.mp3", audio_format="mp3"
    )
    job = AudioProcessingJob.objects.create(meeting=meeting, recording=rec)

    stt_out = {"provider": "openai_whisper", "language": "en", "full_text": "Ship release today.", "segments": [{"start": 0.0, "end": 2.0, "text": "Ship release today."}]}
    sum_out = {"executive_summary": "Ship release.", "detailed_summary": "Details.", "key_points": [], "topics": [], "keywords": [], "decisions": []}
    ai_out = {"action_items": []}

    with patch("apps.integrations.stt.STTAdapter.transcribe", return_value=stt_out), \
         patch("apps.integrations.diarization.DiarizationAdapter.diarize", side_effect=RuntimeError("Diarization down")), \
         patch("apps.integrations.llm.LLMAdapter.complete_json", side_effect=[sum_out, ai_out]):
        res = run_meeting_ai_pipeline_task(str(job.id))

    assert res["status"] == "completed"
    meeting.refresh_from_db()
    assert meeting.status == "analysis_completed"
