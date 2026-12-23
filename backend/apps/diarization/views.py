from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.diarization.models import Speaker
from apps.diarization.serializers import SpeakerSerializer
from apps.meetings.models import MeetingParticipant
from apps.organizations.models import OrganizationMembership
from apps.rbac.services import RBACService


class SpeakerViewSet(viewsets.ModelViewSet):
    serializer_class = SpeakerSerializer
    permission_classes = [permissions.IsAuthenticated]
    filterset_fields = ["meeting", "is_unknown"]

    def get_queryset(self):
        user = self.request.user
        qs = Speaker.objects.select_related("meeting", "participant")
        if user.is_superuser:
            return qs
        org_ids = OrganizationMembership.objects.filter(
            user=user, is_active=True
        ).values_list("organization_id", flat=True)
        return qs.filter(meeting__organization_id__in=org_ids)

    @action(detail=True, methods=["post"])
    def assign_participant(self, request, pk=None):
        speaker = self.get_object()
        if not RBACService.has_permission(
            request.user,
            "meeting.update",
            organization_id=speaker.meeting.organization_id,
            workspace_id=speaker.meeting.workspace_id,
        ):
            return Response({"detail": "Permission denied."}, status=status.HTTP_403_FORBIDDEN)

        participant_id = request.data.get("participant_id")
        display_name = request.data.get("display_name")

        if participant_id:
            participant = MeetingParticipant.objects.filter(
                id=participant_id, meeting=speaker.meeting
            ).first()
            if not participant:
                return Response(
                    {"detail": "Participant not found in this meeting."},
                    status=status.HTTP_404_NOT_FOUND,
                )
            speaker.participant = participant
            speaker.display_name = display_name or participant.display_name or participant.email
            speaker.is_unknown = False
        elif display_name:
            speaker.display_name = display_name
            speaker.is_unknown = False
        else:
            return Response(
                {"detail": "Provide participant_id or display_name."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        speaker.save(update_fields=["participant", "display_name", "is_unknown", "updated_at"])
        return Response(SpeakerSerializer(speaker).data)

    @action(detail=False, methods=["get"])
    def timeline(self, request):
        meeting_id = request.query_params.get("meeting")
        if not meeting_id:
            return Response({"detail": "meeting query parameter is required."}, status=400)
        from apps.transcription.models import Transcription

        transcript = (
            Transcription.objects.filter(meeting_id=meeting_id, is_current=True)
            .prefetch_related("segments__speaker")
            .first()
        )
        if not transcript:
            return Response([])
        timeline = [
            {
                "segment_id": str(seg.id),
                "speaker_id": str(seg.speaker_id) if seg.speaker_id else None,
                "speaker_name": seg.speaker.display_name if seg.speaker else seg.speaker_label,
                "color": seg.speaker.color if seg.speaker else "#2563EB",
                "start_time": seg.start_time,
                "end_time": seg.end_time,
            }
            for seg in transcript.segments.all()
        ]
        return Response(timeline)
