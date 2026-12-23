from rest_framework import serializers

from apps.rbac.models import Permission, Role, RoleAssignmentHistory, UserRole


class PermissionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Permission
        fields = ["id", "code", "name", "module", "description"]


class RoleSerializer(serializers.ModelSerializer):
    permissions = PermissionSerializer(many=True, read_only=True)
    permission_codes = serializers.ListField(
        child=serializers.CharField(), write_only=True, required=False
    )

    class Meta:
        model = Role
        fields = [
            "id",
            "name",
            "slug",
            "scope",
            "description",
            "is_system_role",
            "organization_id",
            "permissions",
            "permission_codes",
            "created_at",
        ]
        read_only_fields = ["id", "is_system_role", "created_at"]


class UserRoleSerializer(serializers.ModelSerializer):
    role_name = serializers.CharField(source="role.name", read_only=True)
    role_slug = serializers.CharField(source="role.slug", read_only=True)
    user_email = serializers.EmailField(source="user.email", read_only=True)

    class Meta:
        model = UserRole
        fields = [
            "id",
            "user",
            "user_email",
            "role",
            "role_name",
            "role_slug",
            "organization_id",
            "workspace_id",
            "is_active",
            "created_at",
        ]


class AssignRoleSerializer(serializers.Serializer):
    user_id = serializers.UUIDField()
    role_slug = serializers.SlugField()
    organization_id = serializers.UUIDField(required=False, allow_null=True)
    workspace_id = serializers.UUIDField(required=False, allow_null=True)
    reason = serializers.CharField(required=False, allow_blank=True, default="")


class RoleAssignmentHistorySerializer(serializers.ModelSerializer):
    user_email = serializers.EmailField(source="user.email", read_only=True)
    role_slug = serializers.CharField(source="role.slug", read_only=True)
    actor_email = serializers.EmailField(source="actor.email", read_only=True, default=None)

    class Meta:
        model = RoleAssignmentHistory
        fields = [
            "id",
            "user_email",
            "role_slug",
            "action",
            "organization_id",
            "workspace_id",
            "actor_email",
            "reason",
            "created_at",
        ]
