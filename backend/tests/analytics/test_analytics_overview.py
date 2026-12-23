import pytest
from django.utils import timezone

from apps.meetings.models import Meeting
from apps.tasks.models import Task


@pytest.mark.django_db
def test_analytics_overview_computes_real_records(api_client, org_setup):
    owner, org, ws = org_setup
    Meeting.objects.create(
        organization=org, workspace=ws, organizer=owner, title="M1", scheduled_start=timezone.now()
    )
    Task.objects.create(
        organization=org, workspace=ws, created_by=owner, title="T1", status="completed"
    )
    api_client.force_authenticate(user=owner)
    resp = api_client.get(f"/api/v1/analytics/overview/?organization={org.id}")
    assert resp.status_code == 200
    assert resp.data["summary"]["total_meetings"] == 1
    assert resp.data["summary"]["tasks_completed"] == 1
