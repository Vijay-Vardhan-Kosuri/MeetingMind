import hashlib
import os
from pathlib import Path

from django.conf import settings
from django.http import FileResponse, Http404
from mutagen import File as MutagenFile
from rest_framework import parsers, permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.audit.services import AuditService
from apps.core.storage import RecordingStorageService
from apps.meetings.models import Meeting
from apps.organizations.models import OrganizationMembership
from apps.rbac.services import RBACService
from apps.recordings.models import (
    SUPPORTED_AUDIO_FORMATS,
    SUPPORTED_MIME_TYPES,
    AudioProcessingJob,
    MeetingRecording,
)
from apps.recordings.serializers import AudioProcessingJobSerializer, MeetingRecordingSerializer
from apps.recordings.tasks import run_meeting_ai_pipeline_task


def _extract_audio_metadata(file_path: Path) -> dict:
    meta = {"duration_seconds": 0.0, "sample_rate": None, "channels": None}
    try:
        audio = MutagenFile(str(file_path))
        if audio and getattr(audio, "info", None):
            meta["duration_seconds"] = round(float(getattr(audio.info, "length", 0.0) or 0.0), 2)
            meta["sample_rate"] = getattr(audio.info, "sample_rate", None)
            meta["channels"] = getattr(audio.info, "channels", None)
    except Exception:
        pass
    return meta


def _validate_audio_file(file_name: str, file_size: int, content_type: str = "") -> tuple[str, str | None]:
    ext = Path(file_name).suffix.lstrip(".").lower()
    if ext not in SUPPORTED_AUDIO_FORMATS:
        return ext, f"Unsupported audio format '.{ext}'. Supported: {', '.join(SUPPORTED_AUDIO_FORMATS)}."
    max_bytes = settings.MAX_AUDIO_UPLOAD_MB * 1024 * 1024
    if file_size > max_bytes:
        return ext, f"File size exceeds maximum limit of {settings.MAX_AUDIO_UPLOAD_MB} MB."
    if content_type and content_type not in SUPPORTED_MIME_TYPES and not content_type.startswith("audio/"):
        return ext, f"Invalid MIME type '{content_type}' for audio recording."
    return ext, None


class RecordingViewSet(viewsets.ModelViewSet):
    serializer_class = MeetingRecordingSerializer
    permission_classes = [permissions.IsAuthenticated]
    parser_classes = [parsers.MultiPartParser, parsers.FormParser, parsers.JSONParser]
    filterset_fields = ["meeting", "upload_status", "audio_format", "is_current"]

    def get_queryset(self):
        user = self.request.user
        qs = MeetingRecording.objects.select_related("meeting", "uploaded_by")
        if user.is_superuser:
            return qs
        org_ids = OrganizationMembership.objects.filter(
            user=user, is_active=True
        ).values_list("organization_id", flat=True)
        return qs.filter(meeting__organization_id__in=org_ids)

    def create(self, request, *args, **kwargs):
        meeting_id = request.data.get("meeting")
        uploaded_file = request.FILES.get("file")
        if not meeting_id or not uploaded_file:
            return Response(
                {"detail": "Both 'meeting' and 'file' are required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        meeting = Meeting.objects.filter(id=meeting_id).first()
        if not meeting:
            return Response({"detail": "Meeting not found."}, status=status.HTTP_404_NOT_FOUND)

        if not RBACService.has_permission(
            request.user,
            "recording.upload",
            organization_id=meeting.organization_id,
            workspace_id=meeting.workspace_id,
        ):
            return Response({"detail": "Permission denied."}, status=status.HTTP_403_FORBIDDEN)

        content_type = getattr(uploaded_file, "content_type", "")
        ext, err = _validate_audio_file(uploaded_file.name, uploaded_file.size, content_type)
        if err:
            return Response({"detail": err}, status=status.HTTP_400_BAD_REQUEST)

        MeetingRecording.objects.filter(meeting=meeting, is_current=True).update(is_current=False)

        storage = RecordingStorageService()
        rel_path = f"recordings/{meeting.organization_id}/{meeting.id}/{uploaded_file.name}"
        saved_path = storage.save_file(rel_path, uploaded_file)
        abs_path = storage.get_absolute_path(saved_path)
        meta = _extract_audio_metadata(abs_path) if abs_path.exists() else {}

        sha256 = hashlib.sha256()
        if abs_path.exists():
            with open(abs_path, "rb") as f:
                for chunk in iter(lambda: f.read(8192), b""):
                    sha256.update(chunk)

        recording = MeetingRecording.objects.create(
            meeting=meeting,
            uploaded_by=request.user,
            file_name=uploaded_file.name,
            file_path=saved_path,
            file_size=uploaded_file.size,
            mime_type=content_type or f"audio/{ext}",
            audio_format=ext,
            duration_seconds=meta.get("duration_seconds", 0.0),
            sample_rate=meta.get("sample_rate"),
            channels=meta.get("channels"),
            upload_status="completed",
            checksum_sha256=sha256.hexdigest(),
            is_current=True,
        )

        meeting.status = "recording_uploaded"
        meeting.save(update_fields=["status", "updated_at"])

        AuditService.log(
            actor=request.user,
            action="recording.uploaded",
            resource_type="MeetingRecording",
            resource_id=str(recording.id),
            organization_id=meeting.organization_id,
            workspace_id=meeting.workspace_id,
            metadata={"file_name": recording.file_name, "size": recording.file_size},
        )
        return Response(self.get_serializer(recording).data, status=status.HTTP_201_CREATED)

    @action(detail=False, methods=["post"], url_path="chunked/init")
    def init_chunked(self, request):
        meeting_id = request.data.get("meeting")
        file_name = request.data.get("file_name", "")
        file_size = int(request.data.get("file_size", 0))
        total_chunks = int(request.data.get("total_chunks", 1))
        mime_type = request.data.get("mime_type", "")

        meeting = Meeting.objects.filter(id=meeting_id).first()
        if not meeting:
            return Response({"detail": "Meeting not found."}, status=status.HTTP_404_NOT_FOUND)
        if not RBACService.has_permission(
            request.user,
            "recording.upload",
            organization_id=meeting.organization_id,
            workspace_id=meeting.workspace_id,
        ):
            return Response({"detail": "Permission denied."}, status=status.HTTP_403_FORBIDDEN)

        ext, err = _validate_audio_file(file_name, file_size, mime_type)
        if err:
            return Response({"detail": err}, status=status.HTTP_400_BAD_REQUEST)

        recording = MeetingRecording.objects.create(
            meeting=meeting,
            uploaded_by=request.user,
            file_name=file_name,
            file_size=file_size,
            mime_type=mime_type or f"audio/{ext}",
            audio_format=ext,
            upload_status="uploading",
            total_chunks=total_chunks,
            uploaded_chunks=0,
            is_current=False,
        )
        return Response(self.get_serializer(recording).data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=["post"], url_path="chunked/part")
    def upload_chunk(self, request, pk=None):
        recording = self.get_object()
        chunk_index = int(request.data.get("chunk_index", 0))
        chunk_file = request.FILES.get("chunk")
        if not chunk_file:
            return Response({"detail": "Chunk file is required."}, status=status.HTTP_400_BAD_REQUEST)

        chunk_dir = Path(settings.MEDIA_ROOT) / "chunks" / str(recording.id)
        chunk_dir.mkdir(parents=True, exist_ok=True)
        chunk_path = chunk_dir / f"part_{chunk_index:05d}"
        with open(chunk_path, "wb") as dest:
            for c in chunk_file.chunks():
                dest.write(c)

        recording.uploaded_chunks = len(list(chunk_dir.glob("part_*")))
        recording.save(update_fields=["uploaded_chunks", "updated_at"])
        return Response(self.get_serializer(recording).data)

    @action(detail=True, methods=["post"], url_path="chunked/complete")
    def complete_chunked(self, request, pk=None):
        recording = self.get_object()
        chunk_dir = Path(settings.MEDIA_ROOT) / "chunks" / str(recording.id)
        parts = sorted(chunk_dir.glob("part_*")) if chunk_dir.exists() else []
        if not parts:
            recording.upload_status = "failed"
            recording.save(update_fields=["upload_status", "updated_at"])
            return Response({"detail": "No uploaded chunks found."}, status=status.HTTP_400_BAD_REQUEST)

        rel_path = f"recordings/{recording.meeting.organization_id}/{recording.meeting_id}/{recording.file_name}"
        abs_path = Path(settings.MEDIA_ROOT) / rel_path
        abs_path.parent.mkdir(parents=True, exist_ok=True)
        with open(abs_path, "wb") as out:
            for part in parts:
                out.write(part.read_bytes())
                part.unlink()
        try:
            chunk_dir.rmdir()
        except OSError:
            pass

        meta = _extract_audio_metadata(abs_path)
        MeetingRecording.objects.filter(meeting=recording.meeting, is_current=True).update(
            is_current=False
        )
        recording.file_path = rel_path
        recording.file_size = abs_path.stat().st_size
        recording.duration_seconds = meta.get("duration_seconds", 0.0)
        recording.sample_rate = meta.get("sample_rate")
        recording.channels = meta.get("channels")
        recording.upload_status = "completed"
        recording.is_current = True
        recording.save()

        recording.meeting.status = "recording_uploaded"
        recording.meeting.save(update_fields=["status", "updated_at"])
        return Response(self.get_serializer(recording).data)

    @action(detail=True, methods=["get"])
    def stream(self, request, pk=None):
        recording = self.get_object()
        if not RBACService.has_permission(
            request.user,
            "recording.download",
            organization_id=recording.meeting.organization_id,
            workspace_id=recording.meeting.workspace_id,
        ):
            return Response({"detail": "Permission denied."}, status=status.HTTP_403_FORBIDDEN)

        storage = RecordingStorageService()
        abs_path = storage.get_absolute_path(recording.file_path)
        if not abs_path.exists():
            raise Http404("Recording file not found on storage.")
        response = FileResponse(
            open(abs_path, "rb"),
            content_type=recording.mime_type or "application/octet-stream",
        )
        response["Content-Disposition"] = f'inline; filename="{os.path.basename(recording.file_name)}"'
        response["Accept-Ranges"] = "bytes"
        return response

    @action(detail=True, methods=["post"])
    def process(self, request, pk=None):
        recording = self.get_object()
        meeting = recording.meeting
        if not RBACService.has_permission(
            request.user,
            "transcription.start",
            organization_id=meeting.organization_id,
            workspace_id=meeting.workspace_id,
        ):
            return Response({"detail": "Permission denied."}, status=status.HTTP_403_FORBIDDEN)

        job = AudioProcessingJob.objects.create(
            meeting=meeting,
            recording=recording,
            job_type=request.data.get("job_type", "full_pipeline"),
            status="queued",
            progress_percent=5,
            current_step="Queued for AI processing",
        )
        meeting.status = "queued"
        meeting.save(update_fields=["status", "updated_at"])

        language = request.data.get("language", "auto")
        task = run_meeting_ai_pipeline_task.delay(str(job.id), language=language)
        job.celery_task_id = getattr(task, "id", "") or ""
        job.save(update_fields=["celery_task_id", "updated_at"])

        return Response(AudioProcessingJobSerializer(job).data, status=status.HTTP_202_ACCEPTED)

    @action(detail=True, methods=["get"])
    def jobs(self, request, pk=None):
        recording = self.get_object()
        jobs = AudioProcessingJob.objects.filter(recording=recording)
        return Response(AudioProcessingJobSerializer(jobs, many=True).data)

    def destroy(self, request, *args, **kwargs):
        recording = self.get_object()
        if not RBACService.has_permission(
            request.user,
            "recording.delete",
            organization_id=recording.meeting.organization_id,
            workspace_id=recording.meeting.workspace_id,
        ):
            return Response({"detail": "Permission denied."}, status=status.HTTP_403_FORBIDDEN)
        storage = RecordingStorageService()
        if recording.file_path:
            storage.delete_file(recording.file_path)
        recording.soft_delete()
        AuditService.log(
            actor=request.user,
            action="recording.deleted",
            resource_type="MeetingRecording",
            resource_id=str(recording.id),
            organization_id=recording.meeting.organization_id,
        )
        return Response(status=status.HTTP_204_NO_CONTENT)
