from django.contrib import admin

from apps.organizations.models import Invitation, Organization, OrganizationMembership


@admin.register(Organization)
class OrganizationAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "industry", "owner", "data_retention_days", "created_at")
    search_fields = ("name", "slug", "industry")
    list_filter = ("allow_ai_training",)


@admin.register(OrganizationMembership)
class OrganizationMembershipAdmin(admin.ModelAdmin):
    list_display = ("organization", "user", "role_slug", "is_active", "joined_at")
    list_filter = ("role_slug", "is_active")
    search_fields = ("organization__name", "user__email")


@admin.register(Invitation)
class InvitationAdmin(admin.ModelAdmin):
    list_display = ("email", "organization", "role_slug", "status", "expires_at", "created_at")
    list_filter = ("status", "role_slug")
    search_fields = ("email", "organization__name")
