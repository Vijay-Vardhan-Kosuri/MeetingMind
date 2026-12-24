from django.contrib import admin

from apps.meetings.models import Meeting, MeetingAgenda, MeetingAttachment, MeetingParticipant


@admin.register(Meeting)
class MeetingAdmin(admin.ModelAdmin):
    list_display = ("title", "organization", "workspace", "status", "meeting_type", "scheduled_start")
    list_filter = ("status", "meeting_type", "is_confidential")
    search_fields = ("title", "description", "category")


@admin.register(MeetingParticipant)
class MeetingParticipantAdmin(admin.ModelAdmin):
    list_display = ("meeting", "email", "display_name", "role", "attendance_status")
    list_filter = ("role", "attendance_status")
    search_fields = ("email", "display_name", "meeting__title")


@admin.register(MeetingAgenda)
class MeetingAgendaAdmin(admin.ModelAdmin):
    list_display = ("meeting", "title", "duration_minutes", "order", "is_completed")
    list_filter = ("is_completed",)


@admin.register(MeetingAttachment)
class MeetingAttachmentAdmin(admin.ModelAdmin):
    list_display = ("meeting", "file_name", "file_size", "uploaded_by", "created_at")
