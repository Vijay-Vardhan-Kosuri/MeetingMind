from django.conf import settings
from django.db import models

from apps.core.models import SoftDeleteModel, TimestampedModel
from apps.organizations.models import Organization
from apps.workspaces.models import Workspace


class Meeting(SoftDeleteModel):
    STATUS_CHOICES = [
        ("scheduled", "Scheduled"),
        ("recording_uploaded", "Recording Uploaded"),
        ("queued", "Queued for Processing"),
        ("processing", "Processing"),
        ("transcription_completed", "Transcription Completed"),
        ("analysis_completed", "Analysis Completed"),
        ("failed", "Failed"),
        ("archived", "Archived"),
    ]

    TYPE_CHOICES = [
        ("standup", "Daily Standup"),
        ("planning", "Sprint / Project Planning"),
        ("review", "Review / Retrospective"),
        ("client", "Client Meeting"),
        ("executive", "Executive Briefing"),
        ("one_on_one", "1:1 Meeting"),
        ("general", "General"),
    ]

    organization = models.ForeignKey(
        Organization, on_delete=models.CASCADE, related_name="meetings"
    )
    workspace = models.ForeignKey(
        Workspace, on_delete=models.CASCADE, related_name="meetings"
    )
    organizer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name="organized_meetings",
    )
    title = models.CharField(max_length=255, db_index=True)
    description = models.TextField(blank=True, default="")
    meeting_type = models.CharField(max_length=40, choices=TYPE_CHOICES, default="general")
    category = models.CharField(max_length=80, blank=True, default="")
    tags = models.JSONField(default=list, blank=True)
    scheduled_start = models.DateTimeField(db_index=True)
    scheduled_end = models.DateTimeField(null=True, blank=True)
    duration_minutes = models.PositiveIntegerField(default=30)
    status = models.CharField(
        max_length=40, choices=STATUS_CHOICES, default="scheduled", db_index=True
    )
    location_or_link = models.CharField(max_length=255, blank=True, default="")
    notes = models.TextField(blank=True, default="")
    is_confidential = models.BooleanField(default=False)

    class Meta:
        db_table = "meetings"
        ordering = ["-scheduled_start"]
        indexes = [
            models.Index(fields=["organization", "workspace", "status"]),
            models.Index(fields=["organization", "scheduled_start"]),
        ]

    def __str__(self) -> str:
        return self.title


class MeetingParticipant(TimestampedModel):
    ROLE_CHOICES = [
        ("organizer", "Organizer"),
        ("presenter", "Presenter"),
        ("participant", "Participant"),
        ("optional", "Optional"),
    ]
    ATTENDANCE_CHOICES = [
        ("invited", "Invited"),
        ("accepted", "Accepted"),
        ("declined", "Declined"),
        ("attended", "Attended"),
    ]

    meeting = models.ForeignKey(Meeting, on_delete=models.CASCADE, related_name="participants")
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="meeting_participations",
    )
    email = models.EmailField()
    display_name = models.CharField(max_length=150, blank=True, default="")
    role = models.CharField(max_length=30, choices=ROLE_CHOICES, default="participant")
    attendance_status = models.CharField(
        max_length=30, choices=ATTENDANCE_CHOICES, default="invited"
    )

    class Meta:
        db_table = "meeting_participants"
        unique_together = [("meeting", "email")]


class MeetingAgenda(TimestampedModel):
    meeting = models.ForeignKey(Meeting, on_delete=models.CASCADE, related_name="agendas")
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True, default="")
    duration_minutes = models.PositiveIntegerField(default=10)
    order = models.PositiveIntegerField(default=0)
    is_completed = models.BooleanField(default=False)

    class Meta:
        db_table = "meeting_agendas"
        ordering = ["order", "created_at"]


class MeetingAttachment(TimestampedModel):
    meeting = models.ForeignKey(Meeting, on_delete=models.CASCADE, related_name="attachments")
    uploaded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True
    )
    file = models.FileField(upload_to="meeting_attachments/")
    file_name = models.CharField(max_length=255)
    file_size = models.PositiveBigIntegerField(default=0)
    mime_type = models.CharField(max_length=120, blank=True, default="")

    class Meta:
        db_table = "meeting_attachments"
        ordering = ["-created_at"]
