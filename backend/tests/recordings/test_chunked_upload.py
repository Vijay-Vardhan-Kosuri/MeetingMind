import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from django.utils import timezone

from apps.meetings.models import Meeting


@pytest.mark.django_db
def test_chunked_recording_upload_workflow(api_client, org_setup, settings, tmp_path):
    settings.MEDIA_ROOT = tmp_path
    owner, org, ws = org_setup
    meeting = Meeting.objects.create(
        organization=org, workspace=ws, organizer=owner, title="Chunked", scheduled_start=timezone.now()
    )
    api_client.force_authenticate(user=owner)
    init = api_client.post(
        "/api/v1/recordings/chunked/init/",
        {"meeting": str(meeting.id), "file_name": "call.wav", "file_size": 100, "total_chunks": 2},
        format="json",
    )
    assert init.status_code == 201
    rec_id = init.data["id"]

    p0 = SimpleUploadedFile("p0", b"RIFF1234", content_type="application/octet-stream")
    p1 = SimpleUploadedFile("p1", b"WAVE5678", content_type="application/octet-stream")
    assert api_client.post(
        f"/api/v1/recordings/{rec_id}/chunked/part/", {"chunk_index": 0, "chunk": p0}, format="multipart"
    ).status_code == 200
    assert api_client.post(
        f"/api/v1/recordings/{rec_id}/chunked/part/", {"chunk_index": 1, "chunk": p1}, format="multipart"
    ).status_code == 200

    comp = api_client.post(f"/api/v1/recordings/{rec_id}/chunked/complete/")
    assert comp.status_code == 200
    assert comp.data["upload_status"] == "completed"
    assert comp.data["is_current"] is True
