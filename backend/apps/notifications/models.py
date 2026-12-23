from django.conf import settings
from django.db import models

from apps.core.models import TimestampedModel


class Notification(TimestampedModel):
    EVENT_TYPES = [
        ("meeting_invitation", "Meeting Invitation"),
        ("meeting_update", "Meeting Update"),
        ("recording_uploaded", "Recording Uploaded"),
        ("transcription_completed", "Transcription Completed"),
        ("summary_generated", "Summary Generated"),
        ("task_assigned", "New Task Assignment"),
        ("task_reassigned", "Task Reassignment"),
        ("upcoming_deadline", "Upcoming Deadline"),
        ("overdue_task", "Overdue Task"),
        ("task_completed", "Task Completion"),
        ("workspace_invitation", "Workspace Invitation"),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="notifications"
    )
    event_type = models.CharField(max_length=40, choices=EVENT_TYPES, db_index=True)
    title = models.CharField(max_length=255)
    message = models.TextField(blank=True, default="")
    resource_type = models.CharField(max_length=60, blank=True, default="")
    resource_id = models.CharField(max_length=120, blank=True, default="")
    is_read = models.BooleanField(default=False, db_index=True)
    read_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "notifications"
        ordering = ["-created_at"]


class NotificationPreference(TimestampedModel):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="notification_preferences"
    )
    in_app_enabled = models.BooleanField(default=True)
    email_enabled = models.BooleanField(default=True)
    meeting_reminders = models.BooleanField(default=True)
    task_assignments = models.BooleanField(default=True)
    deadline_reminders = models.BooleanField(default=True)
    ai_processing_alerts = models.BooleanField(default=True)

    class Meta:
        db_table = "notification_preferences"


class NotificationDeliveryLog(TimestampedModel):
    notification = models.ForeignKey(
        Notification, on_delete=models.CASCADE, related_name="delivery_logs"
    )
    channel = models.CharField(max_length=20, default="in_app")
    status = models.CharField(max_length=20, default="delivered")
    error_message = models.TextField(blank=True, default="")

    class Meta:
        db_table = "notification_delivery_logs"
        ordering = ["-created_at"]
