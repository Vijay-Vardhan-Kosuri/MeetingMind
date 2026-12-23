from django.http import HttpResponse
from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.audit.services import AuditService
from apps.organizations.models import OrganizationMembership
from apps.rbac.services import RBACService
from apps.transcription.models import Transcription
from apps.transcription.serializers import TranscriptionSerializer
from apps.transcription.services import TranscriptionService


class TranscriptionViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = TranscriptionSerializer
    permission_classes = [permissions.IsAuthenticated]
    filterset_fields = ["meeting", "is_current", "language", "status"]

    def get_queryset(self):
        user = self.request.user
        qs = Transcription.objects.select_related("meeting").prefetch_related("segments__speaker")
        if user.is_superuser:
            return qs
        org_ids = OrganizationMembership.objects.filter(
            user=user, is_active=True
        ).values_list("organization_id", flat=True)
        return qs.filter(meeting__organization_id__in=org_ids)

    @action(detail=True, methods=["post"])
    def edit(self, request, pk=None):
        transcript = self.get_object()
        meeting = transcript.meeting
        if not RBACService.has_permission(
            request.user,
            "transcription.edit",
            organization_id=meeting.organization_id,
            workspace_id=meeting.workspace_id,
        ):
            return Response({"detail": "Permission denied."}, status=status.HTTP_403_FORBIDDEN)

        segments = request.data.get("segments", [])
        if not segments:
            return Response(
                {"detail": "segments list is required."}, status=status.HTTP_400_BAD_REQUEST
            )
        edit_note = request.data.get("edit_note", "")
        new_version = TranscriptionService.create_edited_version(
            source_transcription=transcript,
            edited_segments=segments,
            actor=request.user,
            edit_note=edit_note,
        )
        AuditService.log(
            actor=request.user,
            action="transcription.edited",
            resource_type="Transcription",
            resource_id=str(new_version.id),
            organization_id=meeting.organization_id,
            workspace_id=meeting.workspace_id,
            metadata={"version": new_version.version},
        )
        return Response(TranscriptionSerializer(new_version).data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=["get"])
    def versions(self, request, pk=None):
        transcript = self.get_object()
        versions = Transcription.objects.filter(meeting=transcript.meeting).order_by("-version")
        return Response(TranscriptionSerializer(versions, many=True).data)

    @action(detail=True, methods=["get"])
    def export(self, request, pk=None):
        transcript = self.get_object()
        fmt = request.query_params.get("export_format", "txt").lower()
        lines = []
        for seg in transcript.segments.all():
            speaker = seg.speaker.display_name if seg.speaker else seg.speaker_label
            lines.append(f"[{seg.start_time:.2f}s - {seg.end_time:.2f}s] {speaker}: {seg.text}")
        content = "\n".join(lines) if lines else transcript.full_text
        resp = HttpResponse(content, content_type="text/plain; charset=utf-8")
        resp["Content-Disposition"] = (
            f'attachment; filename="transcript_v{transcript.version}.{fmt}"'
        )
        return resp
