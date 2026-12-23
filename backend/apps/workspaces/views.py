from django.contrib.auth import get_user_model
from django.db import transaction
from django.db.models import Q
from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.audit.services import AuditService
from apps.organizations.models import OrganizationMembership
from apps.rbac.services import RBACService
from apps.workspaces.models import Workspace, WorkspaceActivityLog, WorkspaceMembership
from apps.workspaces.serializers import (
    WorkspaceActivityLogSerializer,
    WorkspaceMembershipSerializer,
    WorkspaceSerializer,
)

User = get_user_model()


class WorkspaceViewSet(viewsets.ModelViewSet):
    serializer_class = WorkspaceSerializer
    permission_classes = [permissions.IsAuthenticated]
    filterset_fields = ["organization", "visibility"]
    search_fields = ["name", "description"]

    def get_queryset(self):
        user = self.request.user
        if user.is_superuser:
            return Workspace.objects.select_related("organization").all()
        org_ids = OrganizationMembership.objects.filter(
            user=user, is_active=True
        ).values_list("organization_id", flat=True)
        member_ws_ids = WorkspaceMembership.objects.filter(
            user=user, is_active=True
        ).values_list("workspace_id", flat=True)
        return Workspace.objects.select_related("organization").filter(
            Q(id__in=member_ws_ids)
            | Q(organization_id__in=org_ids, visibility="organization")
        ).distinct()

    @transaction.atomic
    def create(self, request, *args, **kwargs):
        org_id = request.data.get("organization")
        if not org_id:
            return Response(
                {"detail": "organization is required."}, status=status.HTTP_400_BAD_REQUEST
            )
        if not RBACService.has_permission(request.user, "workspace.create", organization_id=org_id):
            return Response({"detail": "Permission denied."}, status=status.HTTP_403_FORBIDDEN)
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        ws = serializer.save(created_by=request.user)
        WorkspaceMembership.objects.create(
            workspace=ws,
            user=request.user,
            role_slug="workspace_admin",
            is_active=True,
            added_by=request.user,
        )
        RBACService.assign_role(
            user=request.user,
            role_slug="workspace_admin",
            organization_id=ws.organization_id,
            workspace_id=ws.id,
            actor=request.user,
            reason="Workspace creator",
        )
        WorkspaceActivityLog.objects.create(
            workspace=ws,
            actor=request.user,
            action="workspace.created",
            details={"name": ws.name},
        )
        AuditService.log(
            actor=request.user,
            action="workspace.created",
            resource_type="Workspace",
            resource_id=str(ws.id),
            organization_id=ws.organization_id,
            workspace_id=ws.id,
        )
        return Response(self.get_serializer(ws).data, status=status.HTTP_201_CREATED)

    def update(self, request, *args, **kwargs):
        ws = self.get_object()
        if not RBACService.has_permission(
            request.user, "workspace.manage", organization_id=ws.organization_id, workspace_id=ws.id
        ):
            return Response({"detail": "Permission denied."}, status=status.HTTP_403_FORBIDDEN)
        resp = super().update(request, *args, **kwargs)
        WorkspaceActivityLog.objects.create(
            workspace=ws, actor=request.user, action="workspace.updated"
        )
        return resp

    def destroy(self, request, *args, **kwargs):
        ws = self.get_object()
        if not RBACService.has_permission(
            request.user, "workspace.manage", organization_id=ws.organization_id, workspace_id=ws.id
        ):
            return Response({"detail": "Permission denied."}, status=status.HTTP_403_FORBIDDEN)
        ws.soft_delete()
        AuditService.log(
            actor=request.user,
            action="workspace.deleted",
            resource_type="Workspace",
            resource_id=str(ws.id),
            organization_id=ws.organization_id,
            workspace_id=ws.id,
        )
        return Response(status=status.HTTP_204_NO_CONTENT)

    @action(detail=True, methods=["get", "post"])
    def members(self, request, pk=None):
        ws = self.get_object()
        if request.method == "GET":
            members = WorkspaceMembership.objects.filter(
                workspace=ws, is_active=True
            ).select_related("user")
            return Response(WorkspaceMembershipSerializer(members, many=True).data)

        if not RBACService.has_permission(
            request.user, "workspace.manage", organization_id=ws.organization_id, workspace_id=ws.id
        ):
            return Response({"detail": "Permission denied."}, status=status.HTTP_403_FORBIDDEN)

        user_id = request.data.get("user_id")
        role_slug = request.data.get("role_slug", "member")
        if not OrganizationMembership.objects.filter(
            organization=ws.organization, user_id=user_id, is_active=True
        ).exists():
            return Response(
                {"detail": "User must be an active member of the parent organization."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        target_user = User.objects.get(id=user_id)
        membership, _ = WorkspaceMembership.objects.update_or_create(
            workspace=ws,
            user=target_user,
            defaults={"role_slug": role_slug, "is_active": True, "added_by": request.user},
        )
        RBACService.assign_role(
            user=target_user,
            role_slug=role_slug,
            organization_id=ws.organization_id,
            workspace_id=ws.id,
            actor=request.user,
        )
        WorkspaceActivityLog.objects.create(
            workspace=ws,
            actor=request.user,
            action="workspace.member_added",
            details={"email": target_user.email, "role_slug": role_slug},
        )
        return Response(WorkspaceMembershipSerializer(membership).data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=["delete"], url_path="members/(?P<user_id>[0-9a-f-]+)")
    def remove_member(self, request, pk=None, user_id=None):
        ws = self.get_object()
        if not RBACService.has_permission(
            request.user, "workspace.manage", organization_id=ws.organization_id, workspace_id=ws.id
        ):
            return Response({"detail": "Permission denied."}, status=status.HTTP_403_FORBIDDEN)
        membership = WorkspaceMembership.objects.filter(
            workspace=ws, user_id=user_id, is_active=True
        ).select_related("user").first()
        if not membership:
            return Response({"detail": "Workspace member not found."}, status=status.HTTP_404_NOT_FOUND)
        membership.is_active = False
        membership.save(update_fields=["is_active", "updated_at"])
        RBACService.revoke_role(
            membership.user,
            membership.role_slug,
            organization_id=ws.organization_id,
            workspace_id=ws.id,
            actor=request.user,
        )
        WorkspaceActivityLog.objects.create(
            workspace=ws,
            actor=request.user,
            action="workspace.member_removed",
            details={"email": membership.user.email},
        )
        return Response(status=status.HTTP_204_NO_CONTENT)

    @action(detail=True, methods=["get"])
    def activity(self, request, pk=None):
        ws = self.get_object()
        logs = WorkspaceActivityLog.objects.filter(workspace=ws).select_related("actor")[:100]
        return Response(WorkspaceActivityLogSerializer(logs, many=True).data)
