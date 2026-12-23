from django.conf import settings
from django.db import models

from apps.core.models import SoftDeleteModel, TimestampedModel
from apps.meetings.models import Meeting

SUPPORTED_AUDIO_FORMATS = ("mp3", "wav", "m4a", "aac", "flac", "ogg")
SUPPORTED_MIME_TYPES = {
    "audio/mpeg",
    "audio/mp3",
    "audio/wav",
    "audio/x-wav",
    "audio/wave",
    "audio/mp4",
    "audio/m4a",
    "audio/x-m4a",
    "audio/aac",
    "audio/flac",
    "audio/x-flac",
    "audio/ogg",
    "application/ogg",
}


class MeetingRecording(SoftDeleteModel):
    UPLOAD_STATUS_CHOICES = [
        ("initiating", "Initiating"),
        ("uploading", "Uploading"),
        ("completed", "Completed"),
        ("failed", "Failed"),
    ]

    meeting = models.ForeignKey(Meeting, on_delete=models.CASCADE, related_name="recordings")
    uploaded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name="uploaded_recordings",
    )
    file_name = models.CharField(max_length=255)
    file_path = models.CharField(max_length=500, blank=True, default="")
    file_size = models.PositiveBigIntegerField(default=0)
    mime_type = models.CharField(max_length=120, blank=True, default="")
    audio_format = models.CharField(max_length=16, db_index=True)
    duration_seconds = models.FloatField(default=0.0)
    sample_rate = models.PositiveIntegerField(null=True, blank=True)
    channels = models.PositiveSmallIntegerField(null=True, blank=True)
    upload_status = models.CharField(
        max_length=20, choices=UPLOAD_STATUS_CHOICES, default="completed", db_index=True
    )
    total_chunks = models.PositiveIntegerField(default=1)
    uploaded_chunks = models.PositiveIntegerField(default=1)
    checksum_sha256 = models.CharField(max_length=64, blank=True, default="")
    is_current = models.BooleanField(default=True, db_index=True)

    class Meta:
        db_table = "meeting_recordings"
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"{self.file_name} ({self.meeting_id})"


class AudioProcessingJob(TimestampedModel):
    JOB_TYPE_CHOICES = [
        ("full_pipeline", "Full AI Pipeline"),
        ("transcription", "Transcription"),
        ("diarization", "Speaker Diarization"),
        ("summarization", "Summarization"),
        ("action_items", "Action Item Extraction"),
    ]
    STATUS_CHOICES = [
        ("queued", "Queued"),
        ("running", "Running"),
        ("completed", "Completed"),
        ("failed", "Failed"),
        ("retrying", "Retrying"),
    ]

    meeting = models.ForeignKey(Meeting, on_delete=models.CASCADE, related_name="processing_jobs")
    recording = models.ForeignKey(
        MeetingRecording, on_delete=models.CASCADE, related_name="processing_jobs"
    )
    job_type = models.CharField(max_length=30, choices=JOB_TYPE_CHOICES, default="full_pipeline")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="queued", db_index=True)
    progress_percent = models.PositiveSmallIntegerField(default=0)
    current_step = models.CharField(max_length=120, blank=True, default="Queued")
    celery_task_id = models.CharField(max_length=120, blank=True, default="")
    error_message = models.TextField(blank=True, default="")
    retry_count = models.PositiveSmallIntegerField(default=0)
    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "audio_processing_jobs"
        ordering = ["-created_at"]
