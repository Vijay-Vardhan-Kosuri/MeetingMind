import pytest


@pytest.mark.django_db
def test_notification_preferences_respected(auth_client):
    client, user = auth_client
    client.patch("/api/v1/notifications/preferences/", {"in_app_enabled": False}, format="json")
    from apps.notifications.services import NotificationService

    notif = NotificationService.notify(user=user, event_type="meeting_update", title="Muted")
    assert notif is None
