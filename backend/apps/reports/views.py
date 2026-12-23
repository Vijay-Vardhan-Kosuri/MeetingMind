from pathlib import Path

from django.conf import settings
from django.http import FileResponse, Http404
from rest_framework import permissions, serializers, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.audit.services import AuditService
from apps.rbac.services import RBACService
from apps.reports.models import ExportJob
from apps.reports.services import ReportGeneratorService


class ExportJobSerializer(serializers.ModelSerializer):
    download_url = serializers.SerializerMethodField()

    class Meta:
        model = ExportJob
        fields = [
            "id",
            "user",
            "organization",
            "meeting",
            "report_type",
            "export_format",
            "status",
            "download_url",
            "error_message",
            "created_at",
        ]
        read_only_fields = ["id", "user", "status", "download_url", "error_message", "created_at"]

    def get_download_url(self, obj) -> str | None:
        if obj.status == "completed" and obj.file_path:
            return f"/api/v1/reports/{obj.id}/download/"
        return None


class ExportJobViewSet(viewsets.ModelViewSet):
    serializer_class = ExportJobSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return ExportJob.objects.filter(user=self.request.user)

    def create(self, request, *args, **kwargs):
        org_id = request.data.get("organization")
        if not RBACService.has_permission(
            request.user, "report.export", organization_id=org_id
        ):
            return Response({"detail": "Permission denied."}, status=status.HTTP_403_FORBIDDEN)

        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        job = serializer.save(user=request.user)
        try:
            ReportGeneratorService.generate_export(job)
        except Exception as exc:
            job.status = "failed"
            job.error_message = str(exc)
            job.save(update_fields=["status", "error_message", "updated_at"])
            return Response(ExportJobSerializer(job).data, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

        AuditService.log(
            actor=request.user,
            action="report.exported",
            resource_type="ExportJob",
            resource_id=str(job.id),
            organization_id=job.organization_id,
            metadata={"report_type": job.report_type, "format": job.export_format},
        )
        return Response(ExportJobSerializer(job).data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=["get"])
    def download(self, request, pk=None):
        job = self.get_object()
        if not job.file_path:
            raise Http404("Export file not generated.")
        abs_path = Path(settings.MEDIA_ROOT) / job.file_path
        if not abs_path.exists():
            raise Http404("Export file missing from storage.")
        return FileResponse(
            open(abs_path, "rb"),
            as_attachment=True,
            filename=abs_path.name,
        )
