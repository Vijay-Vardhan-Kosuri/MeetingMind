import logging

from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer
from django.conf import settings
from django.core.mail import send_mail

from apps.notifications.models import (
    Notification,
    NotificationDeliveryLog,
    NotificationPreference,
)

logger = logging.getLogger(__name__)


class NotificationService:
    @classmethod
    def notify(
        cls,
        *,
        user,
        event_type: str,
        title: str,
        message: str = "",
        resource_type: str = "",
        resource_id: str = "",
    ) -> Notification | None:
        if not user or not user.is_active:
            return None

        prefs, _ = NotificationPreference.objects.get_or_create(user=user)
        if not prefs.in_app_enabled:
            return None

        notif = Notification.objects.create(
            user=user,
            event_type=event_type,
            title=title,
            message=message,
            resource_type=resource_type,
            resource_id=str(resource_id),
        )
        NotificationDeliveryLog.objects.create(
            notification=notif, channel="in_app", status="delivered"
        )

        # Push over WebSocket if connected
        try:
            channel_layer = get_channel_layer()
            if channel_layer:
                async_to_sync(channel_layer.group_send)(
                    f"user_notifications_{user.id}",
                    {
                        "type": "notify_message",
                        "payload": {
                            "id": str(notif.id),
                            "event_type": notif.event_type,
                            "title": notif.title,
                            "message": notif.message,
                            "resource_type": notif.resource_type,
                            "resource_id": notif.resource_id,
                            "created_at": notif.created_at.isoformat(),
                        },
                    },
                )
        except Exception as exc:
            logger.debug("WS notification skipped: %s", exc)

        if prefs.email_enabled:
            try:
                send_mail(
                    subject=f"[MeetingMind] {title}",
                    message=message or title,
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    recipient_list=[user.email],
                    fail_silently=False,
                )
                NotificationDeliveryLog.objects.create(
                    notification=notif, channel="email", status="delivered"
                )
            except Exception as exc:
                NotificationDeliveryLog.objects.create(
                    notification=notif,
                    channel="email",
                    status="failed",
                    error_message=str(exc),
                )
        return notif
