import pytest
from django.utils import timezone

from apps.meetings.models import Meeting
from apps.transcription.models import Transcription, TranscriptSegment


@pytest.mark.django_db
def test_global_search_across_meetings_and_transcripts(api_client, create_user, org_setup):
    owner, org, ws = org_setup
    meeting = Meeting.objects.create(
        organization=org,
        workspace=ws,
        organizer=owner,
        title="Kubernetes Migration Plan",
        scheduled_start=timezone.now(),
    )
    t = Transcription.objects.create(meeting=meeting, is_current=True, full_text="Rollout ingress.")
    TranscriptSegment.objects.create(
        transcription=t, start_time=12.5, end_time=16.0, text="Rollout ingress controller"
    )

    api_client.force_authenticate(user=owner)
    res = api_client.get("/api/v1/search/?q=ingress")
    assert res.status_code == 200
    assert len(res.data["transcript_segments"]) == 1
    assert res.data["transcript_segments"][0]["start_time"] == 12.5

    outsider = create_user(email="outsider_search@other.test")
    api_client.force_authenticate(user=outsider)
    blocked = api_client.get("/api/v1/search/?q=ingress")
    assert blocked.status_code == 200
    assert len(blocked.data["transcript_segments"]) == 0
