from rest_framework import serializers

from apps.summarization.models import MeetingDecision, SummaryVersion


class MeetingDecisionSerializer(serializers.ModelSerializer):
    class Meta:
        model = MeetingDecision
        fields = [
            "id",
            "meeting",
            "summary",
            "title",
            "description",
            "decision_owner",
            "source_timestamp",
            "status",
            "created_at",
        ]
        read_only_fields = ["id", "meeting", "summary", "created_at"]


class SummaryVersionSerializer(serializers.ModelSerializer):
    decisions = MeetingDecisionSerializer(many=True, read_only=True)

    class Meta:
        model = SummaryVersion
        fields = [
            "id",
            "meeting",
            "transcription",
            "version",
            "is_current",
            "summary_length",
            "executive_summary",
            "detailed_summary",
            "key_points",
            "topics",
            "keywords",
            "problems_discussed",
            "suggestions",
            "unresolved_questions",
            "highlights",
            "conclusions",
            "sentiment",
            "provider",
            "edited_by",
            "decisions",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "meeting",
            "transcription",
            "version",
            "is_current",
            "provider",
            "edited_by",
            "created_at",
            "updated_at",
        ]
