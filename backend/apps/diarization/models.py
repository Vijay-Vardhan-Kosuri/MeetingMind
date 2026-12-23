from django.db import models

from apps.core.models import TimestampedModel
from apps.meetings.models import Meeting, MeetingParticipant


class Speaker(TimestampedModel):
    """Detected or identified speaker within a meeting."""

    meeting = models.ForeignKey(Meeting, on_delete=models.CASCADE, related_name="speakers")
    speaker_label = models.CharField(max_length=80)  # e.g., "Speaker 1"
    display_name = models.CharField(max_length=150)
    participant = models.ForeignKey(
        MeetingParticipant,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="speaker_profiles",
    )
    is_unknown = models.BooleanField(default=True)
    color = models.CharField(max_length=20, default="#2563EB")
    total_speaking_seconds = models.FloatField(default=0.0)
    segment_count = models.PositiveIntegerField(default=0)

    class Meta:
        db_table = "speakers"
        unique_together = [("meeting", "speaker_label")]
        ordering = ["speaker_label"]

    def __str__(self) -> str:
        return f"{self.display_name} ({self.speaker_label})"
