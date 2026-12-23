import pytest
from django.utils import timezone


@pytest.mark.django_db
def test_meeting_create_search_and_archive(api_client, org_setup):
    owner, org, ws = org_setup
    api_client.force_authenticate(user=owner)
    res = api_client.post(
        "/api/v1/meetings/",
        {
            "workspace": str(ws.id),
            "title": "Architecture Review",
            "meeting_type": "review",
            "scheduled_start": timezone.now().isoformat(),
            "duration_minutes": 60,
            "participant_emails": ["peer@acme.test"],
        },
        format="json",
    )
    assert res.status_code == 201
    meeting_id = res.data["id"]

    search = api_client.get("/api/v1/meetings/?search=Architecture")
    assert search.data["count"] == 1

    arch = api_client.post(f"/api/v1/meetings/{meeting_id}/archive/")
    assert arch.status_code == 200
    assert arch.data["status"] == "archived"
