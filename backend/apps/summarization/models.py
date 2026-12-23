from django.conf import settings
from django.db import models

from apps.core.models import TimestampedModel
from apps.meetings.models import Meeting
from apps.transcription.models import Transcription


class SummaryVersion(TimestampedModel):
    LENGTH_CHOICES = [
        ("short", "Short"),
        ("medium", "Medium"),
        ("detailed", "Detailed"),
    ]

    meeting = models.ForeignKey(Meeting, on_delete=models.CASCADE, related_name="summaries")
    transcription = models.ForeignKey(
        Transcription, on_delete=models.SET_NULL, null=True, blank=True, related_name="summaries"
    )
    version = models.PositiveIntegerField(default=1)
    is_current = models.BooleanField(default=True, db_index=True)
    summary_length = models.CharField(max_length=20, choices=LENGTH_CHOICES, default="medium")
    executive_summary = models.TextField(blank=True, default="")
    detailed_summary = models.TextField(blank=True, default="")
    key_points = models.JSONField(default=list, blank=True)
    topics = models.JSONField(default=list, blank=True)
    keywords = models.JSONField(default=list, blank=True)
    problems_discussed = models.JSONField(default=list, blank=True)
    suggestions = models.JSONField(default=list, blank=True)
    unresolved_questions = models.JSONField(default=list, blank=True)
    highlights = models.JSONField(default=list, blank=True)
    conclusions = models.TextField(blank=True, default="")
    sentiment = models.CharField(max_length=40, blank=True, default="neutral")
    provider = models.CharField(max_length=50, default="openai")
    edited_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True
    )

    class Meta:
        db_table = "summary_versions"
        ordering = ["-version", "-created_at"]


class MeetingDecision(TimestampedModel):
    STATUS_CHOICES = [
        ("proposed", "Proposed"),
        ("confirmed", "Confirmed"),
        ("deferred", "Deferred"),
    ]

    meeting = models.ForeignKey(Meeting, on_delete=models.CASCADE, related_name="decisions")
    summary = models.ForeignKey(
        SummaryVersion, on_delete=models.SET_NULL, null=True, blank=True, related_name="decisions"
    )
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True, default="")
    decision_owner = models.CharField(max_length=150, blank=True, default="")
    source_timestamp = models.FloatField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="confirmed")

    class Meta:
        db_table = "meeting_decisions"
        ordering = ["created_at"]
