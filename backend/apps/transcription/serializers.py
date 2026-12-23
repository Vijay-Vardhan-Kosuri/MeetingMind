from rest_framework import serializers

from apps.transcription.models import Transcription, TranscriptSegment


class TranscriptSegmentSerializer(serializers.ModelSerializer):
    speaker_display_name = serializers.SerializerMethodField()

    class Meta:
        model = TranscriptSegment
        fields = [
            "id",
            "transcription",
            "speaker",
            "speaker_label",
            "speaker_display_name",
            "sequence_number",
            "start_time",
            "end_time",
            "text",
            "confidence",
            "is_edited",
        ]

    def get_speaker_display_name(self, obj) -> str:
        if obj.speaker:
            return obj.speaker.display_name
        return obj.speaker_label


class TranscriptionSerializer(serializers.ModelSerializer):
    segments = TranscriptSegmentSerializer(many=True, read_only=True)

    class Meta:
        model = Transcription
        fields = [
            "id",
            "meeting",
            "recording",
            "version",
            "is_current",
            "language",
            "provider",
            "status",
            "full_text",
            "word_count",
            "edited_by",
            "edit_note",
            "segments",
            "created_at",
            "updated_at",
        ]
