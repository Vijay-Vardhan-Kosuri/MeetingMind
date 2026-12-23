from rest_framework import serializers

from apps.recordings.models import AudioProcessingJob, MeetingRecording


class MeetingRecordingSerializer(serializers.ModelSerializer):
    download_url = serializers.SerializerMethodField()

    class Meta:
        model = MeetingRecording
        fields = [
            "id",
            "meeting",
            "uploaded_by",
            "file_name",
            "file_size",
            "mime_type",
            "audio_format",
            "duration_seconds",
            "sample_rate",
            "channels",
            "upload_status",
            "total_chunks",
            "uploaded_chunks",
            "is_current",
            "download_url",
            "created_at",
            "updated_at",
        ]
        read_only_fields = fields

    def get_download_url(self, obj) -> str:
        return f"/api/v1/recordings/{obj.id}/stream/"


class AudioProcessingJobSerializer(serializers.ModelSerializer):
    class Meta:
        model = AudioProcessingJob
        fields = [
            "id",
            "meeting",
            "recording",
            "job_type",
            "status",
            "progress_percent",
            "current_step",
            "celery_task_id",
            "error_message",
            "retry_count",
            "started_at",
            "completed_at",
            "created_at",
        ]
        read_only_fields = fields
