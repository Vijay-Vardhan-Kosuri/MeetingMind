from django.conf import settings
from django.db import models

from apps.core.models import SoftDeleteModel, TimestampedModel
from apps.meetings.models import Meeting
from apps.transcription.models import Transcription


class ActionItem(SoftDeleteModel):
    PRIORITY_CHOICES = [
        ("low", "Low"),
        ("medium", "Medium"),
        ("high", "High"),
        ("urgent", "Urgent"),
    ]
    REVIEW_STATUS_CHOICES = [
        ("pending_review", "Pending Review"),
        ("approved", "Approved"),
        ("rejected", "Rejected"),
        ("converted", "Converted to Task"),
    ]

    meeting = models.ForeignKey(Meeting, on_delete=models.CASCADE, related_name="action_items")
    transcription = models.ForeignKey(
        Transcription, on_delete=models.SET_NULL, null=True, blank=True
    )
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True, default="")
    mentioned_assignee_name = models.CharField(max_length=150, blank=True, default="")
    confirmed_assignee = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="confirmed_action_items",
    )
    is_owner_uncertain = models.BooleanField(default=True)
    priority = models.CharField(max_length=20, choices=PRIORITY_CHOICES, default="medium")
    suggested_deadline = models.DateField(null=True, blank=True)
    confirmed_deadline = models.DateField(null=True, blank=True)
    source_segment_text = models.TextField(blank=True, default="")
    source_timestamp = models.FloatField(null=True, blank=True)
    extraction_confidence = models.FloatField(null=True, blank=True)
    review_status = models.CharField(
        max_length=20, choices=REVIEW_STATUS_CHOICES, default="pending_review", db_index=True
    )
    is_duplicate = models.BooleanField(default=False)
    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="reviewed_action_items",
    )
    linked_task_id = models.UUIDField(null=True, blank=True)

    class Meta:
        db_table = "action_items"
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return self.title


class ActionItemHistory(TimestampedModel):
    action_item = models.ForeignKey(
        ActionItem, on_delete=models.CASCADE, related_name="history"
    )
    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True
    )
    action = models.CharField(max_length=80)
    details = models.JSONField(default=dict, blank=True)

    class Meta:
        db_table = "action_item_history"
        ordering = ["-created_at"]
