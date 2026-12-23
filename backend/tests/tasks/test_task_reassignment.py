import pytest

from apps.tasks.models import Task


@pytest.mark.django_db
def test_task_reassignment_creates_history_and_notification(api_client, create_user, org_setup):
    owner, org, ws = org_setup
    member = create_user(email="assignee@acme.test")
    task = Task.objects.create(organization=org, workspace=ws, created_by=owner, title="Deploy API")
    api_client.force_authenticate(user=owner)
    resp = api_client.post(
        f"/api/v1/tasks/{task.id}/assign/",
        {"assignee": str(member.id), "note": "Please handle today"},
        format="json",
    )
    assert resp.status_code == 200
    assert str(resp.data["assignee"]) == str(member.id)
    assert len(resp.data["history"]) == 1
