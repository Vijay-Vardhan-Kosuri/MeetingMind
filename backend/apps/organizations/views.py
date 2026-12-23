from datetime import timedelta

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.mail import send_mail
from django.db import transaction
from django.utils import timezone
from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.audit.services import AuditService
from apps.organizations.models import Invitation, Organization, OrganizationMembership
from apps.organizations.serializers import (
    CreateInvitationSerializer,
    InvitationSerializer,
    OrganizationMembershipSerializer,
    OrganizationSerializer,
)
from apps.rbac.services import RBACService

User = get_user_model()


class OrganizationViewSet(viewsets.ModelViewSet):
    serializer_class = OrganizationSerializer
    permission_classes = [permissions.IsAuthenticated]
    search_fields = ["name", "industry", "description"]

    def get_queryset(self):
        user = self.request.user
        if user.is_superuser:
            return Organization.objects.all()
        org_ids = OrganizationMembership.objects.filter(
            user=user, is_active=True
        ).values_list("organization_id", flat=True)
        return Organization.objects.filter(id__in=org_ids)

    @transaction.atomic
    def perform_create(self, serializer):
        org = serializer.save(owner=self.request.user)
        OrganizationMembership.objects.create(
            organization=org,
            user=self.request.user,
            role_slug="organization_admin",
            is_active=True,
        )
        RBACService.assign_role(
            user=self.request.user,
            role_slug="organization_admin",
            organization_id=org.id,
            actor=self.request.user,
            reason="Organization creator",
        )
        AuditService.log(
            actor=self.request.user,
            action="organization.created",
            resource_type="Organization",
            resource_id=str(org.id),
            organization_id=org.id,
            metadata={"name": org.name},
        )

    def update(self, request, *args, **kwargs):
        org = self.get_object()
        if not RBACService.has_permission(request.user, "organization.manage", organization_id=org.id):
            return Response({"detail": "Permission denied."}, status=status.HTTP_403_FORBIDDEN)
        resp = super().update(request, *args, **kwargs)
        AuditService.log(
            actor=request.user,
            action="organization.updated",
            resource_type="Organization",
            resource_id=str(org.id),
            organization_id=org.id,
        )
        return resp

    def destroy(self, request, *args, **kwargs):
        org = self.get_object()
        if not RBACService.has_permission(request.user, "organization.manage", organization_id=org.id):
            return Response({"detail": "Permission denied."}, status=status.HTTP_403_FORBIDDEN)
        org.soft_delete()
        AuditService.log(
            actor=request.user,
            action="organization.deleted",
            resource_type="Organization",
            resource_id=str(org.id),
            organization_id=org.id,
        )
        return Response(status=status.HTTP_204_NO_CONTENT)

    @action(detail=True, methods=["get"])
    def members(self, request, pk=None):
        org = self.get_object()
        members = OrganizationMembership.objects.filter(
            organization=org, is_active=True
        ).select_related("user")
        return Response(OrganizationMembershipSerializer(members, many=True).data)

    @action(detail=True, methods=["post"])
    def invite(self, request, pk=None):
        org = self.get_object()
        if not RBACService.has_permission(request.user, "organization.manage", organization_id=org.id):
            return Response({"detail": "Permission denied."}, status=status.HTTP_403_FORBIDDEN)

        serializer = CreateInvitationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        email = serializer.validated_data["email"].lower().strip()
        role_slug = serializer.validated_data["role_slug"]
        workspace_id = serializer.validated_data.get("workspace_id")

        if OrganizationMembership.objects.filter(
            organization=org, user__email=email, is_active=True
        ).exists():
            return Response(
                {"detail": "User is already an active member of this organization."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        inv = Invitation.objects.create(
            organization=org,
            workspace_id=workspace_id,
            email=email,
            role_slug=role_slug,
            invited_by=request.user,
            expires_at=timezone.now() + timedelta(days=7),
        )
        invite_url = f"{settings.FRONTEND_URL}/invitations/accept?token={inv.token}"
        send_mail(
            subject=f"Invitation to join {org.name} on MeetingMind",
            message=f"You have been invited as {role_slug}. Accept here: {invite_url}",
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[email],
            fail_silently=True,
        )
        AuditService.log(
            actor=request.user,
            action="organization.member_invited",
            resource_type="Invitation",
            resource_id=str(inv.id),
            organization_id=org.id,
            metadata={"email": email, "role_slug": role_slug},
        )
        return Response(InvitationSerializer(inv).data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=["get"])
    def invitations(self, request, pk=None):
        org = self.get_object()
        invs = Invitation.objects.filter(organization=org).select_related("organization", "invited_by")
        return Response(InvitationSerializer(invs, many=True).data)

    @action(detail=True, methods=["post"], url_path="members/(?P<user_id>[0-9a-f-]+)/role")
    def update_member_role(self, request, pk=None, user_id=None):
        org = self.get_object()
        if not RBACService.has_permission(request.user, "role.manage", organization_id=org.id):
            return Response({"detail": "Permission denied."}, status=status.HTTP_403_FORBIDDEN)
        membership = OrganizationMembership.objects.filter(
            organization=org, user_id=user_id, is_active=True
        ).select_related("user").first()
        if not membership:
            return Response({"detail": "Member not found."}, status=status.HTTP_404_NOT_FOUND)
        new_role = request.data.get("role_slug")
        if not new_role:
            return Response({"detail": "role_slug is required."}, status=status.HTTP_400_BAD_REQUEST)
        old_role = membership.role_slug
        membership.role_slug = new_role
        membership.save(update_fields=["role_slug", "updated_at"])
        RBACService.revoke_role(membership.user, old_role, organization_id=org.id, actor=request.user)
        RBACService.assign_role(membership.user, new_role, organization_id=org.id, actor=request.user)
        return Response(OrganizationMembershipSerializer(membership).data)

    @action(detail=True, methods=["delete"], url_path="members/(?P<user_id>[0-9a-f-]+)")
    def remove_member(self, request, pk=None, user_id=None):
        org = self.get_object()
        if not RBACService.has_permission(request.user, "organization.manage", organization_id=org.id):
            return Response({"detail": "Permission denied."}, status=status.HTTP_403_FORBIDDEN)
        membership = OrganizationMembership.objects.filter(
            organization=org, user_id=user_id, is_active=True
        ).select_related("user").first()
        if not membership:
            return Response({"detail": "Member not found."}, status=status.HTTP_404_NOT_FOUND)
        if membership.user_id == org.owner_id:
            return Response(
                {"detail": "Cannot remove organization owner."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        membership.is_active = False
        membership.save(update_fields=["is_active", "updated_at"])
        RBACService.revoke_role(
            membership.user, membership.role_slug, organization_id=org.id, actor=request.user
        )
        # Also revoke workspace memberships in this organization
        from apps.workspaces.models import WorkspaceMembership

        WorkspaceMembership.objects.filter(
            workspace__organization=org, user=membership.user, is_active=True
        ).update(is_active=False)
        RBACService.invalidate_user_cache(membership.user_id)
        AuditService.log(
            actor=request.user,
            action="organization.member_removed",
            resource_type="User",
            resource_id=str(membership.user_id),
            organization_id=org.id,
        )
        return Response(status=status.HTTP_204_NO_CONTENT)


class MyInvitationsView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        invs = Invitation.objects.filter(
            email__iexact=request.user.email, status="pending"
        ).select_related("organization", "invited_by")
        return Response(InvitationSerializer(invs, many=True).data)


class RespondInvitationView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    @transaction.atomic
    def post(self, request, token):
        decision = request.data.get("decision", "accept")
        inv = Invitation.objects.filter(token=token).select_related("organization").first()
        if not inv:
            return Response({"detail": "Invitation not found."}, status=status.HTTP_404_NOT_FOUND)
        if inv.email.lower() != request.user.email.lower():
            return Response(
                {"detail": "This invitation was issued to a different email address."},
                status=status.HTTP_403_FORBIDDEN,
            )
        if inv.status != "pending":
            return Response(
                {"detail": f"Invitation is already {inv.status}."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        if inv.is_expired:
            inv.status = "expired"
            inv.save(update_fields=["status", "updated_at"])
            return Response({"detail": "Invitation has expired."}, status=status.HTTP_400_BAD_REQUEST)

        inv.responded_at = timezone.now()
        if decision == "reject":
            inv.status = "rejected"
            inv.save(update_fields=["status", "responded_at", "updated_at"])
            return Response({"detail": "Invitation rejected.", "status": "rejected"})

        inv.status = "accepted"
        inv.save(update_fields=["status", "responded_at", "updated_at"])
        OrganizationMembership.objects.update_or_create(
            organization=inv.organization,
            user=request.user,
            defaults={"role_slug": inv.role_slug, "is_active": True},
        )
        RBACService.assign_role(
            user=request.user,
            role_slug=inv.role_slug,
            organization_id=inv.organization_id,
            workspace_id=inv.workspace_id,
            actor=inv.invited_by,
            reason="Accepted organization invitation",
        )
        if inv.workspace_id:
            from apps.workspaces.models import Workspace, WorkspaceMembership

            ws = Workspace.objects.filter(id=inv.workspace_id, organization=inv.organization).first()
            if ws:
                WorkspaceMembership.objects.update_or_create(
                    workspace=ws,
                    user=request.user,
                    defaults={"role_slug": inv.role_slug, "is_active": True, "added_by": inv.invited_by},
                )
        return Response({"detail": "Invitation accepted.", "organization_id": str(inv.organization_id)})
