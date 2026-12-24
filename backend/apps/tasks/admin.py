from django.contrib import admin

from apps.tasks.models import Task, TaskAssignment, TaskComment, TaskHistory


@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ("title", "organization", "workspace", "assignee", "priority", "status", "due_date")
    list_filter = ("status", "priority")
    search_fields = ("title", "description", "assignee__email")


@admin.register(TaskAssignment)
class TaskAssignmentAdmin(admin.ModelAdmin):
    list_display = ("task", "assigned_to", "assigned_by", "created_at")


@admin.register(TaskComment)
class TaskCommentAdmin(admin.ModelAdmin):
    list_display = ("task", "author", "created_at")


@admin.register(TaskHistory)
class TaskHistoryAdmin(admin.ModelAdmin):
    list_display = ("task", "action", "actor", "old_value", "new_value", "created_at")
    readonly_fields = ("task", "actor", "action", "old_value", "new_value", "created_at")
