from django.utils.text import slugify
from rest_framework import serializers

from apps.accounts.serializers import UserSummarySerializer
from apps.workspaces.models import Workspace, WorkspaceActivityLog, WorkspaceMembership


class WorkspaceSerializer(serializers.ModelSerializer):
    organization_name = serializers.CharField(source="organization.name", read_only=True)
    member_count = serializers.SerializerMethodField()

    class Meta:
        model = Workspace
        fields = [
            "id",
            "organization",
            "organization_name",
            "name",
            "slug",
            "description",
            "visibility",
            "settings_json",
            "created_by",
            "member_count",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "slug", "created_by", "created_at", "updated_at"]

    def get_member_count(self, obj) -> int:
        return obj.memberships.filter(is_active=True).count()

    def create(self, validated_data):
        org = validated_data["organization"]
        base_slug = slugify(validated_data["name"]) or "workspace"
        slug = base_slug
        counter = 1
        while Workspace.all_objects.filter(organization=org, slug=slug).exists():
            slug = f"{base_slug}-{counter}"
            counter += 1
        validated_data["slug"] = slug
        return super().create(validated_data)


class WorkspaceMembershipSerializer(serializers.ModelSerializer):
    user_details = UserSummarySerializer(source="user", read_only=True)

    class Meta:
        model = WorkspaceMembership
        fields = [
            "id",
            "workspace",
            "user",
            "user_details",
            "role_slug",
            "is_active",
            "created_at",
        ]
        read_only_fields = ["id", "workspace", "created_at"]


class WorkspaceActivityLogSerializer(serializers.ModelSerializer):
    actor_email = serializers.EmailField(source="actor.email", read_only=True, default=None)

    class Meta:
        model = WorkspaceActivityLog
        fields = ["id", "workspace", "actor", "actor_email", "action", "details", "created_at"]
