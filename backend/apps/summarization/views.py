from django.db import transaction
from django.http import HttpResponse
from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.audit.services import AuditService
from apps.meetings.models import Meeting
from apps.organizations.models import OrganizationMembership
from apps.rbac.services import RBACService
from apps.summarization.models import SummaryVersion
from apps.summarization.serializers import SummaryVersionSerializer
from apps.summarization.services import SummarizationService
from apps.transcription.models import Transcription


class SummaryVersionViewSet(viewsets.ModelViewSet):
    serializer_class = SummaryVersionSerializer
    permission_classes = [permissions.IsAuthenticated]
    filterset_fields = ["meeting", "is_current", "summary_length"]

    def get_queryset(self):
        user = self.request.user
        qs = SummaryVersion.objects.select_related("meeting").prefetch_related("decisions")
        if user.is_superuser:
            return qs
        org_ids = OrganizationMembership.objects.filter(
            user=user, is_active=True
        ).values_list("organization_id", flat=True)
        return qs.filter(meeting__organization_id__in=org_ids)

    @action(detail=False, methods=["post"])
    def generate(self, request):
        meeting_id = request.data.get("meeting")
        length = request.data.get("summary_length", "medium")
        meeting = Meeting.objects.filter(id=meeting_id).first()
        if not meeting:
            return Response({"detail": "Meeting not found."}, status=status.HTTP_404_NOT_FOUND)
        if not RBACService.has_permission(
            request.user,
            "summary.generate",
            organization_id=meeting.organization_id,
            workspace_id=meeting.workspace_id,
        ):
            return Response({"detail": "Permission denied."}, status=status.HTTP_403_FORBIDDEN)

        transcript = Transcription.objects.filter(meeting=meeting, is_current=True).first()
        if not transcript:
            return Response(
                {"detail": "No completed transcription found for this meeting."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        try:
            summary = SummarizationService.generate_summary(
                meeting=meeting,
                transcription=transcript,
                summary_length=length,
                actor=request.user,
            )
        except Exception as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_502_BAD_GATEWAY)

        return Response(SummaryVersionSerializer(summary).data, status=status.HTTP_201_CREATED)

    @transaction.atomic
    def update(self, request, *args, **kwargs):
        source = self.get_object()
        meeting = source.meeting
        if not RBACService.has_permission(
            request.user,
            "summary.update",
            organization_id=meeting.organization_id,
            workspace_id=meeting.workspace_id,
        ):
            return Response({"detail": "Permission denied."}, status=status.HTTP_403_FORBIDDEN)

        latest = SummaryVersion.objects.filter(meeting=meeting).order_by("-version").first()
        next_version = (latest.version + 1) if latest else 1
        SummaryVersion.objects.filter(meeting=meeting, is_current=True).update(is_current=False)

        new_summary = SummaryVersion.objects.create(
            meeting=meeting,
            transcription=source.transcription,
            version=next_version,
            is_current=True,
            summary_length=request.data.get("summary_length", source.summary_length),
            executive_summary=request.data.get("executive_summary", source.executive_summary),
            detailed_summary=request.data.get("detailed_summary", source.detailed_summary),
            key_points=request.data.get("key_points", source.key_points),
            topics=request.data.get("topics", source.topics),
            keywords=request.data.get("keywords", source.keywords),
            problems_discussed=request.data.get("problems_discussed", source.problems_discussed),
            suggestions=request.data.get("suggestions", source.suggestions),
            unresolved_questions=request.data.get("unresolved_questions", source.unresolved_questions),
            highlights=request.data.get("highlights", source.highlights),
            conclusions=request.data.get("conclusions", source.conclusions),
            sentiment=request.data.get("sentiment", source.sentiment),
            provider=source.provider,
            edited_by=request.user,
        )
        AuditService.log(
            actor=request.user,
            action="summary.updated",
            resource_type="SummaryVersion",
            resource_id=str(new_summary.id),
            organization_id=meeting.organization_id,
            metadata={"version": new_summary.version},
        )
        return Response(SummaryVersionSerializer(new_summary).data)

    @action(detail=True, methods=["get"])
    def export(self, request, pk=None):
        summary = self.get_object()
        lines = [
            f"# Meeting Summary: {summary.meeting.title} (v{summary.version})",
            "",
            "## Executive Summary",
            summary.executive_summary,
            "",
            "## Detailed Summary",
            summary.detailed_summary,
            "",
            "## Key Points",
            *[f"- {p}" for p in summary.key_points],
            "",
            "## Conclusions",
            summary.conclusions,
        ]
        resp = HttpResponse("\n".join(lines), content_type="text/markdown; charset=utf-8")
        resp["Content-Disposition"] = f'attachment; filename="summary_v{summary.version}.md"'
        return resp
