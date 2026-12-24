from django.contrib import admin

from apps.rbac.models import Permission, Role, RoleAssignmentHistory, RolePermission, UserRole


@admin.register(Permission)
class PermissionAdmin(admin.ModelAdmin):
    list_display = ("code", "name", "module")
    list_filter = ("module",)
    search_fields = ("code", "name")


@admin.register(Role)
class RoleAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "scope", "is_system_role", "organization_id")
    list_filter = ("scope", "is_system_role")
    search_fields = ("name", "slug")


@admin.register(RolePermission)
class RolePermissionAdmin(admin.ModelAdmin):
    list_display = ("role", "permission")


@admin.register(UserRole)
class UserRoleAdmin(admin.ModelAdmin):
    list_display = ("user", "role", "organization_id", "workspace_id", "is_active")
    list_filter = ("is_active", "role__slug")


@admin.register(RoleAssignmentHistory)
class RoleAssignmentHistoryAdmin(admin.ModelAdmin):
    list_display = ("user", "role", "action", "actor", "created_at")
    readonly_fields = ("user", "role", "action", "organization_id", "workspace_id", "actor", "reason", "created_at")
