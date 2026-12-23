from django.urls import re_path

from apps.notifications.consumers import NotificationConsumer
from apps.recordings.consumers import MeetingProcessingConsumer

websocket_urlpatterns = [
    re_path(r"ws/notifications/$", NotificationConsumer.as_asgi()),
    re_path(r"ws/meetings/(?P<meeting_id>[0-9a-f-]+)/processing/$", MeetingProcessingConsumer.as_asgi()),
]
