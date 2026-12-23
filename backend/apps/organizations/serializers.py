from django.utils.text import slugify
from rest_framework import serializers

from apps.accounts.serializers import UserSummarySerializer
from apps.organizations.models import Invitation, Organization, OrganizationMembership


class OrganizationSerializer(serializers.ModelSerializer):
    member_count = serializers.SerializerMethodField()
    workspace_count = serializers.SerializerMethodField()

    class Meta:
        model = Organization
        fields = [
            "id",
            "name",
            "slug",
            "description",
            "industry",
            "website",
            "data_retention_days",
            "allow_ai_training",
            "owner",
            "member_count",
            "workspace_count",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "slug", "owner", "created_at", "updated_at"]

    def get_member_count(self, obj) -> int:
        return obj.memberships.filter(is_active=True).count()

    def get_workspace_count(self, obj) -> int:
        return obj.workspaces.filter(is_deleted=False).count()

    def create(self, validated_data):
        base_slug = slugify(validated_data["name"]) or "org"
        slug = base_slug
        counter = 1
        while Organization.all_objects.filter(slug=slug).exists():
            slug = f"{base_slug}-{counter}"
            counter += 1
        validated_data["slug"] = slug
        return super().create(validated_data)


class OrganizationMembershipSerializer(serializers.ModelSerializer):
    user_details = UserSummarySerializer(source="user", read_only=True)

    class Meta:
        model = OrganizationMembership
        fields = [
            "id",
            "organization",
            "user",
            "user_details",
            "role_slug",
            "is_active",
            "joined_at",
        ]
        read_only_fields = ["id", "organization", "user", "joined_at"]


class InvitationSerializer(serializers.ModelSerializer):
    organization_name = serializers.CharField(source="organization.name", read_only=True)
    invited_by_email = serializers.EmailField(source="invited_by.email", read_only=True)

    class Meta:
        model = Invitation
        fields = [
            "id",
            "organization",
            "organization_name",
            "workspace_id",
            "email",
            "role_slug",
            "invited_by",
            "invited_by_email",
            "token",
            "status",
            "expires_at",
            "responded_at",
            "created_at",
        ]
        read_only_fields = [
            "id",
            "organization",
            "invited_by",
            "token",
            "status",
            "expires_at",
            "responded_at",
            "created_at",
        ]


class CreateInvitationSerializer(serializers.Serializer):
    email = serializers.EmailField()
    role_slug = serializers.ChoiceField(
        choices=[
            "organization_admin",
            "workspace_admin",
            "meeting_manager",
            "team_lead",
            "member",
            "viewer",
            "auditor",
        ],
        default="member",
    )
    workspace_id = serializers.UUIDField(required=False, allow_null=True)
