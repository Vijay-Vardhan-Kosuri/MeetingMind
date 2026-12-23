import secrets

from django.conf import settings
from django.db import models
from django.utils import timezone

from apps.core.models import SoftDeleteModel, TimestampedModel


class Organization(SoftDeleteModel):
    """Top-level tenant boundary for meetings, workspaces, and data isolation."""

    name = models.CharField(max_length=150)
    slug = models.SlugField(max_length=160, unique=True, db_index=True)
    description = models.TextField(blank=True, default="")
    industry = models.CharField(max_length=100, blank=True, default="")
    website = models.URLField(blank=True, default="")
    data_retention_days = models.PositiveIntegerField(default=365)
    allow_ai_training = models.BooleanField(default=False)
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="owned_organizations",
    )

    class Meta:
        db_table = "organizations"
        ordering = ["name"]

    def __str__(self) -> str:
        return self.name


class OrganizationMembership(TimestampedModel):
    organization = models.ForeignKey(
        Organization, on_delete=models.CASCADE, related_name="memberships"
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="organization_memberships"
    )
    role_slug = models.CharField(max_length=60, default="member")
    is_active = models.BooleanField(default=True, db_index=True)
    joined_at = models.DateTimeField(default=timezone.now)

    class Meta:
        db_table = "organization_memberships"
        unique_together = [("organization", "user")]
        indexes = [
            models.Index(fields=["user", "is_active"]),
        ]

    def __str__(self) -> str:
        return f"{self.user_id} in {self.organization_id} ({self.role_slug})"


class Invitation(TimestampedModel):
    STATUS_CHOICES = [
        ("pending", "Pending"),
        ("accepted", "Accepted"),
        ("rejected", "Rejected"),
        ("expired", "Expired"),
    ]

    organization = models.ForeignKey(
        Organization, on_delete=models.CASCADE, related_name="invitations"
    )
    workspace_id = models.UUIDField(null=True, blank=True)
    email = models.EmailField(db_index=True)
    role_slug = models.CharField(max_length=60, default="member")
    invited_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="sent_invitations"
    )
    token = models.CharField(max_length=128, unique=True, default=secrets.token_urlsafe)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="pending", db_index=True)
    expires_at = models.DateTimeField()
    responded_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "invitations"
        ordering = ["-created_at"]

    @property
    def is_expired(self) -> bool:
        return self.status == "expired" or self.expires_at <= timezone.now()
