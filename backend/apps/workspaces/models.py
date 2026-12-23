from django.conf import settings
from django.db import models

from apps.core.models import SoftDeleteModel, TimestampedModel
from apps.organizations.models import Organization


class Workspace(SoftDeleteModel):
    VISIBILITY_CHOICES = [
        ("private", "Private (Members Only)"),
        ("organization", "Organization-Wide"),
    ]

    organization = models.ForeignKey(
        Organization, on_delete=models.CASCADE, related_name="workspaces"
    )
    name = models.CharField(max_length=150)
    slug = models.SlugField(max_length=160, db_index=True)
    description = models.TextField(blank=True, default="")
    visibility = models.CharField(max_length=20, choices=VISIBILITY_CHOICES, default="private")
    settings_json = models.JSONField(default=dict, blank=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name="created_workspaces",
    )

    class Meta:
        db_table = "workspaces"
        unique_together = [("organization", "slug")]
        ordering = ["name"]

    def __str__(self) -> str:
        return f"{self.organization.name} / {self.name}"


class WorkspaceMembership(TimestampedModel):
    workspace = models.ForeignKey(
        Workspace, on_delete=models.CASCADE, related_name="memberships"
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="workspace_memberships"
    )
    role_slug = models.CharField(max_length=60, default="member")
    is_active = models.BooleanField(default=True, db_index=True)
    added_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="added_workspace_members",
    )

    class Meta:
        db_table = "workspace_memberships"
        unique_together = [("workspace", "user")]


class WorkspaceActivityLog(TimestampedModel):
    workspace = models.ForeignKey(
        Workspace, on_delete=models.CASCADE, related_name="activity_logs"
    )
    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True
    )
    action = models.CharField(max_length=120)
    details = models.JSONField(default=dict, blank=True)

    class Meta:
        db_table = "workspace_activity_logs"
        ordering = ["-created_at"]
