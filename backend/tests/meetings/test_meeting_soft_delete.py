import pytest
from django.utils import timezone

from apps.meetings.models import Meeting


@pytest.mark.django_db
def test_meeting_soft_delete_excludes_from_default_queryset(api_client, org_setup):
    owner, org, ws = org_setup
    meeting = Meeting.objects.create(
        organization=org, workspace=ws, organizer=owner, title="To Delete", scheduled_start=timezone.now()
    )
    api_client.force_authenticate(user=owner)
    assert api_client.delete(f"/api/v1/meetings/{meeting.id}/").status_code == 204
    assert Meeting.objects.filter(id=meeting.id).count() == 0
    assert Meeting.all_objects.filter(id=meeting.id, is_deleted=True).count() == 1
