from datetime import timedelta

import pytest
from django.utils import timezone


@pytest.mark.django_db
def test_task_lifecycle_status_and_comments(api_client, org_setup):
    owner, org, ws = org_setup
    api_client.force_authenticate(user=owner)

    yesterday = (timezone.localdate() - timedelta(days=1)).isoformat()
    res = api_client.post(
        "/api/v1/tasks/",
        {
            "workspace": str(ws.id),
            "title": "Finalize Q4 Budget",
            "priority": "high",
            "due_date": yesterday,
        },
        format="json",
    )
    assert res.status_code == 201
    task_id = res.data["id"]
    assert res.data["is_overdue"] is True

    upd = api_client.patch(f"/api/v1/tasks/{task_id}/", {"status": "completed"}, format="json")
    assert upd.status_code == 200
    assert upd.data["status"] == "completed"
    assert upd.data["completed_at"] is not None

    cmt = api_client.post(
        f"/api/v1/tasks/{task_id}/comments/", {"content": "Signed off by finance."}, format="json"
    )
    assert cmt.status_code == 201
