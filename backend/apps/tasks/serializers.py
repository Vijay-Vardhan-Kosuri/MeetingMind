from rest_framework import serializers

from apps.accounts.serializers import UserSummarySerializer
from apps.tasks.models import Task, TaskAttachment, TaskComment, TaskHistory


class TaskCommentSerializer(serializers.ModelSerializer):
    author_details = UserSummarySerializer(source="author", read_only=True)

    class Meta:
        model = TaskComment
        fields = ["id", "task", "author", "author_details", "content", "created_at"]
        read_only_fields = ["id", "task", "author", "created_at"]


class TaskAttachmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = TaskAttachment
        fields = ["id", "task", "uploaded_by", "file", "file_name", "file_size", "created_at"]
        read_only_fields = ["id", "task", "uploaded_by", "file_size", "created_at"]


class TaskHistorySerializer(serializers.ModelSerializer):
    actor_email = serializers.EmailField(source="actor.email", read_only=True, default=None)

    class Meta:
        model = TaskHistory
        fields = ["id", "action", "actor_email", "old_value", "new_value", "created_at"]


class TaskSerializer(serializers.ModelSerializer):
    assignee_details = UserSummarySerializer(source="assignee", read_only=True)
    created_by_details = UserSummarySerializer(source="created_by", read_only=True)
    meeting_title = serializers.CharField(source="meeting.title", read_only=True, default=None)
    is_overdue = serializers.ReadOnlyField()
    comments = TaskCommentSerializer(many=True, read_only=True)
    attachments = TaskAttachmentSerializer(many=True, read_only=True)
    history = TaskHistorySerializer(many=True, read_only=True)

    class Meta:
        model = Task
        fields = [
            "id",
            "organization",
            "workspace",
            "meeting",
            "meeting_title",
            "action_item_id",
            "title",
            "description",
            "assignee",
            "assignee_details",
            "created_by",
            "created_by_details",
            "priority",
            "status",
            "due_date",
            "completed_at",
            "is_overdue",
            "comments",
            "attachments",
            "history",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_by", "completed_at", "created_at", "updated_at"]
