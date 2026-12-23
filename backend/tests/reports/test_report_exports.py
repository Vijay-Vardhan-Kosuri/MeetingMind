import pytest
from django.utils import timezone

from apps.meetings.models import Meeting


@pytest.mark.django_db
@pytest.mark.parametrize("fmt", ["pdf", "docx", "txt", "csv"])
def test_report_export_formats(api_client, org_setup, settings, tmp_path, fmt):
    settings.MEDIA_ROOT = tmp_path
    owner, org, ws = org_setup
    meeting = Meeting.objects.create(
        organization=org,
        workspace=ws,
        organizer=owner,
        title="Export Test Meeting",
        scheduled_start=timezone.now(),
    )
    api_client.force_authenticate(user=owner)
    res = api_client.post(
        "/api/v1/reports/",
        {
            "organization": str(org.id),
            "meeting": str(meeting.id),
            "report_type": "meeting_report",
            "export_format": fmt,
        },
        format="json",
    )
    assert res.status_code == 201
    assert res.data["status"] == "completed"
    dl = api_client.get(res.data["download_url"])
    assert dl.status_code == 200
