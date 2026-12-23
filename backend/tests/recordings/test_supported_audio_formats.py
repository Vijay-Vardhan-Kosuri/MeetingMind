import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from django.utils import timezone

from apps.meetings.models import Meeting


@pytest.mark.django_db
@pytest.mark.parametrize("ext,mime", [
    ("wav", "audio/wav"),
    ("m4a", "audio/mp4"),
    ("aac", "audio/aac"),
    ("flac", "audio/flac"),
    ("ogg", "audio/ogg"),
])
def test_supported_audio_formats_accepted(api_client, org_setup, settings, tmp_path, ext, mime):
    settings.MEDIA_ROOT = tmp_path
    owner, org, ws = org_setup
    meeting = Meeting.objects.create(
        organization=org, workspace=ws, organizer=owner, title=f"Fmt {ext}", scheduled_start=timezone.now()
    )
    api_client.force_authenticate(user=owner)
    f = SimpleUploadedFile(f"audio.{ext}", b"fake-audio-bytes", content_type=mime)
    resp = api_client.post("/api/v1/recordings/", {"meeting": str(meeting.id), "file": f}, format="multipart")
    assert resp.status_code == 201
    assert resp.data["audio_format"] == ext
