from django.contrib.auth import get_user_model
from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.audit.services import AuditService
from apps.rbac.models import Permission, Role, RoleAssignmentHistory, RolePermission, UserRole
from apps.rbac.permissions import HasPermission
from apps.rbac.serializers import (
    AssignRoleSerializer,
    PermissionSerializer,
    RoleAssignmentHistorySerializer,
    RoleSerializer,
    UserRoleSerializer,
)
from apps.rbac.services import RBACService

User = get_user_model()


class PermissionListView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        perms = Permission.objects.all()
        return Response(PermissionSerializer(perms, many=True).data)


class RoleViewSet(viewsets.ModelViewSet):
    queryset = Role.objects.prefetch_related("permissions").all()
    serializer_class = RoleSerializer
    permission_classes = [permissions.IsAuthenticated, HasPermission]
    required_permission = "role.manage"
    filterset_fields = ["scope", "is_system_role", "organization_id"]
    search_fields = ["name", "slug", "description"]

    def get_permissions(self):
        if self.action in ("list", "retrieve"):
            return [permissions.IsAuthenticated()]
        return super().get_permissions()

    def perform_create(self, serializer):
        perm_codes = serializer.validated_data.pop("permission_codes", [])
        role = serializer.save(is_system_role=False)
        for code in perm_codes:
            perm = Permission.objects.filter(code=code).first()
            if perm:
                RolePermission.objects.get_or_create(role=role, permission=perm)

    @action(detail=True, methods=["post"])
    def set_permissions(self, request, pk=None):
        role = self.get_object()
        codes = request.data.get("permission_codes", [])
        RolePermission.objects.filter(role=role).delete()
        for code in codes:
            perm = Permission.objects.filter(code=code).first()
            if perm:
                RolePermission.objects.get_or_create(role=role, permission=perm)
        for user_id in UserRole.objects.filter(role=role, is_active=True).values_list(
            "user_id", flat=True
        ):
            RBACService.invalidate_user_cache(user_id)
        return Response(RoleSerializer(role).data)


class UserRoleManagementView(APIView):
    permission_classes = [permissions.IsAuthenticated, HasPermission]
    required_permission = "role.manage"

    def get(self, request):
        qs = UserRole.objects.filter(is_active=True).select_related("user", "role")
        org_id = request.query_params.get("organization_id")
        ws_id = request.query_params.get("workspace_id")
        if org_id:
            qs = qs.filter(organization_id=org_id)
        if ws_id:
            qs = qs.filter(workspace_id=ws_id)
        return Response(UserRoleSerializer(qs, many=True).data)

    def post(self, request):
        serializer = AssignRoleSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        target_user = User.objects.filter(id=data["user_id"]).first()
        if not target_user:
            return Response({"detail": "User not found."}, status=status.HTTP_404_NOT_FOUND)
        if data["role_slug"] == "super_admin" and not request.user.is_superuser:
            return Response(
                {"detail": "Only Super Admins can assign the super_admin role."},
                status=status.HTTP_403_FORBIDDEN,
            )
        try:
            ur = RBACService.assign_role(
                user=target_user,
                role_slug=data["role_slug"],
                organization_id=data.get("organization_id"),
                workspace_id=data.get("workspace_id"),
                actor=request.user,
                reason=data.get("reason", ""),
            )
        except ValueError as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_400_BAD_REQUEST)

        AuditService.log(
            actor=request.user,
            action="rbac.role_assigned",
            resource_type="UserRole",
            resource_id=str(ur.id),
            organization_id=data.get("organization_id"),
            metadata={"target_user": target_user.email, "role": data["role_slug"]},
        )
        return Response(UserRoleSerializer(ur).data, status=status.HTTP_201_CREATED)

    def delete(self, request):
        serializer = AssignRoleSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        target_user = User.objects.filter(id=data["user_id"]).first()
        if not target_user:
            return Response({"detail": "User not found."}, status=status.HTTP_404_NOT_FOUND)
        RBACService.revoke_role(
            user=target_user,
            role_slug=data["role_slug"],
            organization_id=data.get("organization_id"),
            workspace_id=data.get("workspace_id"),
            actor=request.user,
            reason=data.get("reason", ""),
        )
        AuditService.log(
            actor=request.user,
            action="rbac.role_revoked",
            resource_type="UserRole",
            resource_id=str(target_user.id),
            organization_id=data.get("organization_id"),
            metadata={"target_user": target_user.email, "role": data["role_slug"]},
        )
        return Response({"detail": "Role revoked."})


class RoleAssignmentHistoryView(APIView):
    permission_classes = [permissions.IsAuthenticated, HasPermission]
    required_permission = "role.manage"

    def get(self, request):
        qs = RoleAssignmentHistory.objects.select_related("user", "role", "actor")
        org_id = request.query_params.get("organization_id")
        if org_id:
            qs = qs.filter(organization_id=org_id)
        return Response(RoleAssignmentHistorySerializer(qs[:100], many=True).data)
