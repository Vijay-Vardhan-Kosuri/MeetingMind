import pytest
from django.utils import timezone

from apps.diarization.models import Speaker
from apps.meetings.models import Meeting, MeetingParticipant


@pytest.mark.django_db
def test_speaker_rename_and_participant_mapping(api_client, org_setup):
    owner, org, ws = org_setup
    meeting = Meeting.objects.create(
        organization=org,
        workspace=ws,
        organizer=owner,
        title="Speaker Test",
        scheduled_start=timezone.now(),
    )
    participant = MeetingParticipant.objects.create(
        meeting=meeting, email="alice@acme.test", display_name="Alice Chen"
    )
    spk = Speaker.objects.create(
        meeting=meeting, speaker_label="Speaker 1", display_name="Speaker 1", is_unknown=True
    )
    api_client.force_authenticate(user=owner)
    resp = api_client.post(
        f"/api/v1/diarization/speakers/{spk.id}/assign_participant/",
        {"participant_id": str(participant.id)},
        format="json",
    )
    assert resp.status_code == 200
    assert resp.data["display_name"] == "Alice Chen"
    assert resp.data["is_unknown"] is False
