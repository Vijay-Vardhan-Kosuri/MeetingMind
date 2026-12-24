from django.contrib import admin

from apps.audit.models import AuditLog


@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = ("action", "actor", "resource_type", "resource_id", "ip_address", "created_at")
    list_filter = ("action", "resource_type")
    search_fields = ("action", "resource_type", "resource_id", "actor__email")
    readonly_fields = (
        "actor",
        "action",
        "resource_type",
        "resource_id",
        "organization_id",
        "workspace_id",
        "ip_address",
        "metadata",
        "created_at",
    )

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
