from django.conf import settings
from django.db import models

from apps.core.models import TimestampedModel
from apps.meetings.models import Meeting
from apps.organizations.models import Organization


class ExportJob(TimestampedModel):
    REPORT_TYPE_CHOICES = [
        ("meeting_transcript", "Full Meeting Transcript"),
        ("meeting_summary", "Meeting Summary"),
        ("meeting_minutes", "Meeting Minutes"),
        ("meeting_report", "Full Meeting Report"),
        ("action_items", "Action Item Report"),
        ("tasks", "Task Report"),
        ("analytics", "Analytics Report"),
    ]
    FORMAT_CHOICES = [
        ("pdf", "PDF"),
        ("docx", "DOCX"),
        ("txt", "TXT"),
        ("csv", "CSV"),
    ]
    STATUS_CHOICES = [
        ("pending", "Pending"),
        ("completed", "Completed"),
        ("failed", "Failed"),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="export_jobs"
    )
    organization = models.ForeignKey(
        Organization, on_delete=models.SET_NULL, null=True, blank=True
    )
    meeting = models.ForeignKey(Meeting, on_delete=models.SET_NULL, null=True, blank=True)
    report_type = models.CharField(max_length=40, choices=REPORT_TYPE_CHOICES)
    export_format = models.CharField(max_length=10, choices=FORMAT_CHOICES)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="pending")
    file_path = models.CharField(max_length=500, blank=True, default="")
    error_message = models.TextField(blank=True, default="")

    class Meta:
        db_table = "export_jobs"
        ordering = ["-created_at"]
