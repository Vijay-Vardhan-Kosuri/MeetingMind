import pytest

from apps.tasks.models import Task


@pytest.mark.django_db
def test_task_scope_filters_mine_and_created(api_client, create_user, org_setup):
    owner, org, ws = org_setup
    other = create_user(email="other_t@acme.test")
    Task.objects.create(organization=org, workspace=ws, created_by=owner, assignee=owner, title="Mine")
    Task.objects.create(organization=org, workspace=ws, created_by=owner, assignee=other, title="Others")
    api_client.force_authenticate(user=owner)
    mine = api_client.get("/api/v1/tasks/?scope=mine")
    assert mine.data["count"] == 1
    assert mine.data["results"][0]["title"] == "Mine"
