import pytest

from apps.notifications.services import NotificationService


@pytest.mark.django_db
def test_notifications_mark_read_and_preferences(auth_client):
    client, user = auth_client
    NotificationService.notify(
        user=user,
        event_type="task_assigned",
        title="Task assigned",
        message="Please review.",
    )
    unread = client.get("/api/v1/notifications/unread_count/")
    assert unread.data["unread_count"] == 1

    mark_all = client.post("/api/v1/notifications/mark_all_read/")
    assert mark_all.status_code == 200

    unread2 = client.get("/api/v1/notifications/unread_count/")
    assert unread2.data["unread_count"] == 0
