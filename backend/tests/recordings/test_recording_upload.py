import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from django.utils import timezone

from apps.meetings.models import Meeting


@pytest.mark.django_db
def test_recording_upload_valid_and_invalid_formats(api_client, org_setup, settings, tmp_path):
    settings.MEDIA_ROOT = tmp_path
    owner, org, ws = org_setup
    meeting = Meeting.objects.create(
        organization=org,
        workspace=ws,
        organizer=owner,
        title="Recording Test",
        scheduled_start=timezone.now(),
    )
    api_client.force_authenticate(user=owner)

    bad_file = SimpleUploadedFile("notes.txt", b"not audio", content_type="text/plain")
    bad_resp = api_client.post(
        "/api/v1/recordings/",
        {"meeting": str(meeting.id), "file": bad_file},
        format="multipart",
    )
    assert bad_resp.status_code == 400

    good_file = SimpleUploadedFile("sync.mp3", b"ID3fake-mp3-bytes", content_type="audio/mpeg")
    good_resp = api_client.post(
        "/api/v1/recordings/",
        {"meeting": str(meeting.id), "file": good_file},
        format="multipart",
    )
    assert good_resp.status_code == 201
    assert good_resp.data["audio_format"] == "mp3"
    meeting.refresh_from_db()
    assert meeting.status == "recording_uploaded"
