from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

from apps.accounts.models import LoginHistory, User, UserSession


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ("email", "first_name", "last_name", "is_active", "is_email_verified", "mfa_enabled", "created_at")
    list_filter = ("is_active", "is_staff", "is_email_verified", "mfa_enabled")
    search_fields = ("email", "first_name", "last_name", "job_title")
    ordering = ("-created_at",)
    fieldsets = (
        (None, {"fields": ("email", "password")}),
        ("Personal", {"fields": ("first_name", "last_name", "job_title", "phone", "timezone", "avatar")}),
        ("Security", {"fields": ("is_active", "is_staff", "is_superuser", "is_email_verified", "mfa_enabled")}),
    )
    add_fieldsets = (
        (None, {"classes": ("wide",), "fields": ("email", "first_name", "last_name", "password1", "password2")}),
    )


@admin.register(UserSession)
class UserSessionAdmin(admin.ModelAdmin):
    list_display = ("user", "device_name", "ip_address", "is_active", "last_seen_at")
    list_filter = ("is_active",)
    search_fields = ("user__email", "ip_address")


@admin.register(LoginHistory)
class LoginHistoryAdmin(admin.ModelAdmin):
    list_display = ("email_attempted", "success", "ip_address", "failure_reason", "created_at")
    list_filter = ("success",)
    search_fields = ("email_attempted", "ip_address")
    readonly_fields = ("user", "email_attempted", "ip_address", "user_agent", "success", "failure_reason", "created_at")
