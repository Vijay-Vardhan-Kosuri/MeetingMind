from rest_framework import serializers

from apps.scheduling.models import CalendarEvent


class CalendarEventSerializer(serializers.ModelSerializer):
    class Meta:
        model = CalendarEvent
        fields = [
            "id",
            "organization",
            "workspace",
            "meeting",
            "task",
            "created_by",
            "title",
            "description",
            "event_type",
            "start_time",
            "end_time",
            "timezone",
            "is_all_day",
            "created_at",
        ]
        read_only_fields = ["id", "created_by", "created_at"]
