from rest_framework import serializers

from apps.diarization.models import Speaker


class SpeakerSerializer(serializers.ModelSerializer):
    participant_email = serializers.EmailField(
        source="participant.email", read_only=True, default=None
    )

    class Meta:
        model = Speaker
        fields = [
            "id",
            "meeting",
            "speaker_label",
            "display_name",
            "participant",
            "participant_email",
            "is_unknown",
            "color",
            "total_speaking_seconds",
            "segment_count",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "meeting",
            "speaker_label",
            "total_speaking_seconds",
            "segment_count",
            "created_at",
            "updated_at",
        ]
