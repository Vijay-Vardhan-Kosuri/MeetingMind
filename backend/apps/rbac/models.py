from django.conf import settings
from django.db import models

from apps.core.models import TimestampedModel


class Permission(TimestampedModel):
    """Granular permission identifier (e.g., meeting.create, task.assign)."""

    code = models.CharField(max_length=100, unique=True, db_index=True)
    name = models.CharField(max_length=150)
    module = models.CharField(max_length=60, db_index=True)
    description = models.TextField(blank=True, default="")

    class Meta:
        db_table = "rbac_permissions"
        ordering = ["module", "code"]

    def __str__(self) -> str:
        return self.code


class Role(TimestampedModel):
    """RBAC Role (system-defined or organization-custom)."""

    SCOPE_CHOICES = [
        ("global", "Global"),
        ("organization", "Organization"),
        ("workspace", "Workspace"),
    ]

    name = models.CharField(max_length=100)
    slug = models.SlugField(max_length=100, db_index=True)
    scope = models.CharField(max_length=20, choices=SCOPE_CHOICES, default="organization")
    description = models.TextField(blank=True, default="")
    is_system_role = models.BooleanField(default=False)
    organization_id = models.UUIDField(null=True, blank=True, db_index=True)
    permissions = models.ManyToManyField(
        Permission, through="RolePermission", related_name="roles"
    )

    class Meta:
        db_table = "rbac_roles"
        unique_together = [("slug", "organization_id")]
        ordering = ["scope", "name"]

    def __str__(self) -> str:
        return f"{self.name} ({self.scope})"


class RolePermission(TimestampedModel):
    role = models.ForeignKey(Role, on_delete=models.CASCADE, related_name="role_permissions")
    permission = models.ForeignKey(
        Permission, on_delete=models.CASCADE, related_name="permission_roles"
    )

    class Meta:
        db_table = "rbac_role_permissions"
        unique_together = [("role", "permission")]


class UserRole(TimestampedModel):
    """Assigns a Role to a User globally, for an Organization, or for a Workspace."""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="user_roles"
    )
    role = models.ForeignKey(Role, on_delete=models.CASCADE, related_name="user_assignments")
    organization_id = models.UUIDField(null=True, blank=True, db_index=True)
    workspace_id = models.UUIDField(null=True, blank=True, db_index=True)
    assigned_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="granted_roles",
    )
    is_active = models.BooleanField(default=True, db_index=True)

    class Meta:
        db_table = "rbac_user_roles"
        indexes = [
            models.Index(fields=["user", "organization_id", "is_active"]),
            models.Index(fields=["user", "workspace_id", "is_active"]),
        ]

    def __str__(self) -> str:
        return f"{self.user_id} -> {self.role.slug}"


class RoleAssignmentHistory(TimestampedModel):
    """Immutable audit trail of role grants and revocations."""

    ACTION_CHOICES = [
        ("assigned", "Assigned"),
        ("revoked", "Revoked"),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="role_history"
    )
    role = models.ForeignKey(Role, on_delete=models.CASCADE, related_name="assignment_history")
    action = models.CharField(max_length=20, choices=ACTION_CHOICES)
    organization_id = models.UUIDField(null=True, blank=True)
    workspace_id = models.UUIDField(null=True, blank=True)
    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="performed_role_changes",
    )
    reason = models.CharField(max_length=255, blank=True, default="")

    class Meta:
        db_table = "rbac_role_assignment_history"
        ordering = ["-created_at"]
