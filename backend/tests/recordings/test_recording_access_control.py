import pytest
from django.utils import timezone

from apps.meetings.models import Meeting
from apps.recordings.models import MeetingRecording


@pytest.mark.django_db
def test_unauthorized_user_cannot_stream_recording(api_client, create_user, org_setup):
    owner, org, ws = org_setup
    meeting = Meeting.objects.create(
        organization=org, workspace=ws, organizer=owner, title="Confidential Audio", scheduled_start=timezone.now()
    )
    rec = MeetingRecording.objects.create(
        meeting=meeting, uploaded_by=owner, file_name="a.mp3", file_path="recordings/a.mp3", audio_format="mp3"
    )
    outsider = create_user(email="steal@other.test")
    api_client.force_authenticate(user=outsider)
    assert api_client.get(f"/api/v1/recordings/{rec.id}/stream/").status_code == 404
