from rest_framework import serializers

from apps.accounts.serializers import UserSummarySerializer
from apps.action_items.models import ActionItem, ActionItemHistory


class ActionItemHistorySerializer(serializers.ModelSerializer):
    actor_email = serializers.EmailField(source="actor.email", read_only=True, default=None)

    class Meta:
        model = ActionItemHistory
        fields = ["id", "action", "actor_email", "details", "created_at"]


class ActionItemSerializer(serializers.ModelSerializer):
    confirmed_assignee_details = UserSummarySerializer(source="confirmed_assignee", read_only=True)
    history = ActionItemHistorySerializer(many=True, read_only=True)

    class Meta:
        model = ActionItem
        fields = [
            "id",
            "meeting",
            "transcription",
            "title",
            "description",
            "mentioned_assignee_name",
            "confirmed_assignee",
            "confirmed_assignee_details",
            "is_owner_uncertain",
            "priority",
            "suggested_deadline",
            "confirmed_deadline",
            "source_segment_text",
            "source_timestamp",
            "extraction_confidence",
            "review_status",
            "is_duplicate",
            "reviewed_by",
            "linked_task_id",
            "history",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "reviewed_by", "linked_task_id", "created_at", "updated_at"]
