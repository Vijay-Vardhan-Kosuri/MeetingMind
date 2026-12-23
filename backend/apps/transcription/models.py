from django.conf import settings
from django.db import models

from apps.core.models import TimestampedModel
from apps.meetings.models import Meeting
from apps.recordings.models import MeetingRecording


class Transcription(TimestampedModel):
    STATUS_CHOICES = [
        ("pending", "Pending"),
        ("processing", "Processing"),
        ("completed", "Completed"),
        ("failed", "Failed"),
    ]

    meeting = models.ForeignKey(Meeting, on_delete=models.CASCADE, related_name="transcriptions")
    recording = models.ForeignKey(
        MeetingRecording, on_delete=models.SET_NULL, null=True, blank=True, related_name="transcriptions"
    )
    version = models.PositiveIntegerField(default=1)
    is_current = models.BooleanField(default=True, db_index=True)
    language = models.CharField(max_length=20, default="en")
    provider = models.CharField(max_length=50, default="openai_whisper")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="completed")
    full_text = models.TextField(blank=True, default="")
    word_count = models.PositiveIntegerField(default=0)
    edited_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True
    )
    edit_note = models.CharField(max_length=255, blank=True, default="")

    class Meta:
        db_table = "transcriptions"
        ordering = ["-version", "-created_at"]

    def __str__(self) -> str:
        return f"Transcript v{self.version} for {self.meeting_id}"


class TranscriptSegment(TimestampedModel):
    transcription = models.ForeignKey(
        Transcription, on_delete=models.CASCADE, related_name="segments"
    )
    speaker = models.ForeignKey(
        "diarization.Speaker",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="segments",
    )
    speaker_label = models.CharField(max_length=80, blank=True, default="Speaker 1")
    sequence_number = models.PositiveIntegerField(default=0)
    start_time = models.FloatField(default=0.0)
    end_time = models.FloatField(default=0.0)
    text = models.TextField()
    confidence = models.FloatField(null=True, blank=True)
    is_edited = models.BooleanField(default=False)

    class Meta:
        db_table = "transcript_segments"
        ordering = ["sequence_number", "start_time"]
