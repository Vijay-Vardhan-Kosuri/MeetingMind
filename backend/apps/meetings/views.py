from django.contrib.auth import get_user_model
from django.db import transaction
from django.db.models import Q
from rest_framework import parsers, permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.audit.services import AuditService
from apps.meetings.models import Meeting, MeetingAttachment, MeetingParticipant
from apps.meetings.serializers import (
    MeetingAgendaSerializer,
    MeetingAttachmentSerializer,
    MeetingParticipantSerializer,
    MeetingSerializer,
)
from apps.organizations.models import OrganizationMembership
from apps.rbac.services import RBACService
from apps.workspaces.models import Workspace, WorkspaceMembership

User = get_user_model()


class MeetingViewSet(viewsets.ModelViewSet):
    serializer_class = MeetingSerializer
    permission_classes = [permissions.IsAuthenticated]
    filterset_fields = ["organization", "workspace", "status", "meeting_type", "category"]
    search_fields = ["title", "description", "notes", "category"]
    ordering_fields = ["scheduled_start", "created_at", "title"]

    def get_queryset(self):
        user = self.request.user
        qs = Meeting.objects.select_related("organization", "workspace", "organizer").prefetch_related(
            "participants", "agendas"
        )
        if user.is_superuser:
            return qs
        org_ids = OrganizationMembership.objects.filter(
            user=user, is_active=True
        ).values_list("organization_id", flat=True)
        ws_ids = WorkspaceMembership.objects.filter(
            user=user, is_active=True
        ).values_list("workspace_id", flat=True)
        return qs.filter(
            Q(workspace_id__in=ws_ids)
            | Q(organization_id__in=org_ids, workspace__visibility="organization")
            | Q(participants__user=user)
        ).distinct()

    @transaction.atomic
    def create(self, request, *args, **kwargs):
        org_id = request.data.get("organization")
        ws_id = request.data.get("workspace")
        ws = Workspace.objects.filter(id=ws_id).first()
        if not ws:
            return Response({"detail": "Workspace not found."}, status=status.HTTP_404_NOT_FOUND)
        if org_id and str(ws.organization_id) != str(org_id):
            return Response(
                {"detail": "Workspace does not belong to the specified organization."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        if not RBACService.has_permission(
            request.user, "meeting.create", organization_id=ws.organization_id, workspace_id=ws.id
        ):
            return Response({"detail": "Permission denied."}, status=status.HTTP_403_FORBIDDEN)

        data = request.data.copy()
        data["organization"] = str(ws.organization_id)
        serializer = self.get_serializer(data=data)
        serializer.is_valid(raise_exception=True)
        participant_emails = serializer.validated_data.pop("participant_emails", [])
        meeting = serializer.save(organizer=request.user)

        MeetingParticipant.objects.get_or_create(
            meeting=meeting,
            email=request.user.email,
            defaults={
                "user": request.user,
                "display_name": request.user.full_name,
                "role": "organizer",
                "attendance_status": "accepted",
            },
        )
        for email in participant_emails:
            clean_email = email.lower().strip()
            matched_user = User.objects.filter(email=clean_email).first()
            MeetingParticipant.objects.get_or_create(
                meeting=meeting,
                email=clean_email,
                defaults={
                    "user": matched_user,
                    "display_name": matched_user.full_name if matched_user else clean_email,
                    "role": "participant",
                },
            )

        AuditService.log(
            actor=request.user,
            action="meeting.created",
            resource_type="Meeting",
            resource_id=str(meeting.id),
            organization_id=meeting.organization_id,
            workspace_id=meeting.workspace_id,
            metadata={"title": meeting.title},
        )
        return Response(self.get_serializer(meeting).data, status=status.HTTP_201_CREATED)

    def update(self, request, *args, **kwargs):
        meeting = self.get_object()
        if not RBACService.has_permission(
            request.user,
            "meeting.update",
            organization_id=meeting.organization_id,
            workspace_id=meeting.workspace_id,
        ):
            return Response({"detail": "Permission denied."}, status=status.HTTP_403_FORBIDDEN)
        resp = super().update(request, *args, **kwargs)
        AuditService.log(
            actor=request.user,
            action="meeting.updated",
            resource_type="Meeting",
            resource_id=str(meeting.id),
            organization_id=meeting.organization_id,
            workspace_id=meeting.workspace_id,
        )
        return resp

    def destroy(self, request, *args, **kwargs):
        meeting = self.get_object()
        if not RBACService.has_permission(
            request.user,
            "meeting.delete",
            organization_id=meeting.organization_id,
            workspace_id=meeting.workspace_id,
        ):
            return Response({"detail": "Permission denied."}, status=status.HTTP_403_FORBIDDEN)
        meeting.soft_delete()
        AuditService.log(
            actor=request.user,
            action="meeting.deleted",
            resource_type="Meeting",
            resource_id=str(meeting.id),
            organization_id=meeting.organization_id,
            workspace_id=meeting.workspace_id,
        )
        return Response(status=status.HTTP_204_NO_CONTENT)

    @action(detail=True, methods=["get", "post"])
    def participants(self, request, pk=None):
        meeting = self.get_object()
        if request.method == "GET":
            return Response(
                MeetingParticipantSerializer(meeting.participants.all(), many=True).data
            )
        if not RBACService.has_permission(
            request.user,
            "meeting.update",
            organization_id=meeting.organization_id,
            workspace_id=meeting.workspace_id,
        ):
            return Response({"detail": "Permission denied."}, status=status.HTTP_403_FORBIDDEN)
        serializer = MeetingParticipantSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        email = serializer.validated_data["email"].lower().strip()
        matched_user = User.objects.filter(email=email).first()
        participant, _ = MeetingParticipant.objects.update_or_create(
            meeting=meeting,
            email=email,
            defaults={
                "user": matched_user,
                "display_name": serializer.validated_data.get("display_name")
                or (matched_user.full_name if matched_user else email),
                "role": serializer.validated_data.get("role", "participant"),
            },
        )
        return Response(MeetingParticipantSerializer(participant).data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=["get", "post"])
    def agendas(self, request, pk=None):
        meeting = self.get_object()
        if request.method == "GET":
            return Response(MeetingAgendaSerializer(meeting.agendas.all(), many=True).data)
        if not RBACService.has_permission(
            request.user,
            "meeting.update",
            organization_id=meeting.organization_id,
            workspace_id=meeting.workspace_id,
        ):
            return Response({"detail": "Permission denied."}, status=status.HTTP_403_FORBIDDEN)
        serializer = MeetingAgendaSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        agenda = serializer.save(meeting=meeting)
        return Response(MeetingAgendaSerializer(agenda).data, status=status.HTTP_201_CREATED)

    @action(
        detail=True,
        methods=["get", "post"],
        parser_classes=[parsers.MultiPartParser, parsers.FormParser],
    )
    def attachments(self, request, pk=None):
        meeting = self.get_object()
        if request.method == "GET":
            return Response(
                MeetingAttachmentSerializer(meeting.attachments.all(), many=True).data
            )
        if not RBACService.has_permission(
            request.user,
            "meeting.update",
            organization_id=meeting.organization_id,
            workspace_id=meeting.workspace_id,
        ):
            return Response({"detail": "Permission denied."}, status=status.HTTP_403_FORBIDDEN)
        uploaded = request.FILES.get("file")
        if not uploaded:
            return Response({"detail": "No file provided."}, status=status.HTTP_400_BAD_REQUEST)
        att = MeetingAttachment.objects.create(
            meeting=meeting,
            uploaded_by=request.user,
            file=uploaded,
            file_name=uploaded.name,
            file_size=uploaded.size,
            mime_type=getattr(uploaded, "content_type", ""),
        )
        return Response(MeetingAttachmentSerializer(att).data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=["post"])
    def archive(self, request, pk=None):
        meeting = self.get_object()
        if not RBACService.has_permission(
            request.user,
            "meeting.update",
            organization_id=meeting.organization_id,
            workspace_id=meeting.workspace_id,
        ):
            return Response({"detail": "Permission denied."}, status=status.HTTP_403_FORBIDDEN)
        meeting.status = "archived"
        meeting.save(update_fields=["status", "updated_at"])
        return Response(MeetingSerializer(meeting).data)
