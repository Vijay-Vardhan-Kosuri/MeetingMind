from rest_framework import serializers

from apps.accounts.serializers import UserSummarySerializer
from apps.meetings.models import Meeting, MeetingAgenda, MeetingAttachment, MeetingParticipant


class MeetingParticipantSerializer(serializers.ModelSerializer):
    user_details = UserSummarySerializer(source="user", read_only=True)

    class Meta:
        model = MeetingParticipant
        fields = [
            "id",
            "meeting",
            "user",
            "user_details",
            "email",
            "display_name",
            "role",
            "attendance_status",
            "created_at",
        ]
        read_only_fields = ["id", "meeting", "created_at"]


class MeetingAgendaSerializer(serializers.ModelSerializer):
    class Meta:
        model = MeetingAgenda
        fields = [
            "id",
            "meeting",
            "title",
            "description",
            "duration_minutes",
            "order",
            "is_completed",
            "created_at",
        ]
        read_only_fields = ["id", "meeting", "created_at"]


class MeetingAttachmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = MeetingAttachment
        fields = [
            "id",
            "meeting",
            "uploaded_by",
            "file",
            "file_name",
            "file_size",
            "mime_type",
            "created_at",
        ]
        read_only_fields = ["id", "meeting", "uploaded_by", "file_size", "created_at"]


class MeetingSerializer(serializers.ModelSerializer):
    organizer_details = UserSummarySerializer(source="organizer", read_only=True)
    organization_name = serializers.CharField(source="organization.name", read_only=True)
    workspace_name = serializers.CharField(source="workspace.name", read_only=True)
    participants = MeetingParticipantSerializer(many=True, read_only=True)
    agendas = MeetingAgendaSerializer(many=True, read_only=True)
    participant_emails = serializers.ListField(
        child=serializers.EmailField(), write_only=True, required=False
    )

    class Meta:
        model = Meeting
        fields = [
            "id",
            "organization",
            "organization_name",
            "workspace",
            "workspace_name",
            "organizer",
            "organizer_details",
            "title",
            "description",
            "meeting_type",
            "category",
            "tags",
            "scheduled_start",
            "scheduled_end",
            "duration_minutes",
            "status",
            "location_or_link",
            "notes",
            "is_confidential",
            "participants",
            "agendas",
            "participant_emails",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "organizer", "created_at", "updated_at"]
