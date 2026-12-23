from django.conf import settings
from django.db import models

from apps.core.models import TimestampedModel
from apps.meetings.models import Meeting
from apps.organizations.models import Organization
from apps.tasks.models import Task
from apps.workspaces.models import Workspace


class CalendarEvent(TimestampedModel):
    EVENT_TYPE_CHOICES = [
        ("meeting", "Meeting"),
        ("task_deadline", "Task Deadline"),
        ("reminder", "Reminder"),
    ]

    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name="calendar_events")
    workspace = models.ForeignKey(
        Workspace, on_delete=models.CASCADE, null=True, blank=True, related_name="calendar_events"
    )
    meeting = models.ForeignKey(Meeting, on_delete=models.CASCADE, null=True, blank=True)
    task = models.ForeignKey(Task, on_delete=models.CASCADE, null=True, blank=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True
    )
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True, default="")
    event_type = models.CharField(max_length=30, choices=EVENT_TYPE_CHOICES, default="reminder")
    start_time = models.DateTimeField(db_index=True)
    end_time = models.DateTimeField(null=True, blank=True)
    timezone = models.CharField(max_length=64, default="UTC")
    is_all_day = models.BooleanField(default=False)

    class Meta:
        db_table = "calendar_events"
        ordering = ["start_time"]
