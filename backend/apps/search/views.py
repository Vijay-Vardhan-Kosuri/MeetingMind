from django.db.models import Q
from rest_framework import permissions, serializers, viewsets
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.action_items.models import ActionItem
from apps.diarization.models import Speaker
from apps.meetings.models import Meeting
from apps.organizations.models import OrganizationMembership
from apps.search.models import SavedSearch, SearchHistory
from apps.summarization.models import MeetingDecision, SummaryVersion
from apps.transcription.models import TranscriptSegment


class SearchHistorySerializer(serializers.ModelSerializer):
    class Meta:
        model = SearchHistory
        fields = ["id", "query", "filters", "result_count", "created_at"]


class SavedSearchSerializer(serializers.ModelSerializer):
    class Meta:
        model = SavedSearch
        fields = ["id", "name", "query", "filters", "created_at"]
        read_only_fields = ["id", "created_at"]


class GlobalSearchView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        q = request.query_params.get("q", "").strip()
        org_id = request.query_params.get("organization")
        ws_id = request.query_params.get("workspace")
        date_from = request.query_params.get("date_from")
        date_to = request.query_params.get("date_to")

        if not q:
            return Response(
                {
                    "query": "",
                    "meetings": [],
                    "transcript_segments": [],
                    "summaries": [],
                    "decisions": [],
                    "action_items": [],
                    "speakers": [],
                }
            )

        user = request.user
        if user.is_superuser:
            allowed_orgs = None
        else:
            allowed_orgs = list(
                OrganizationMembership.objects.filter(user=user, is_active=True).values_list(
                    "organization_id", flat=True
                )
            )

        m_qs = Meeting.objects.all()
        if allowed_orgs is not None:
            m_qs = m_qs.filter(organization_id__in=allowed_orgs)
        if org_id:
            m_qs = m_qs.filter(organization_id=org_id)
        if ws_id:
            m_qs = m_qs.filter(workspace_id=ws_id)
        if date_from:
            m_qs = m_qs.filter(scheduled_start__date__gte=date_from)
        if date_to:
            m_qs = m_qs.filter(scheduled_start__date__lte=date_to)

        meetings = m_qs.filter(
            Q(title__icontains=q)
            | Q(description__icontains=q)
            | Q(participants__display_name__icontains=q)
            | Q(participants__email__icontains=q)
        ).distinct()[:20]

        seg_qs = TranscriptSegment.objects.filter(
            transcription__is_current=True, text__icontains=q
        ).select_related("transcription__meeting", "speaker")
        if allowed_orgs is not None:
            seg_qs = seg_qs.filter(transcription__meeting__organization_id__in=allowed_orgs)
        if org_id:
            seg_qs = seg_qs.filter(transcription__meeting__organization_id=org_id)
        if ws_id:
            seg_qs = seg_qs.filter(transcription__meeting__workspace_id=ws_id)
        segments = seg_qs[:25]

        sum_qs = SummaryVersion.objects.filter(is_current=True).filter(
            Q(executive_summary__icontains=q) | Q(detailed_summary__icontains=q)
        ).select_related("meeting")
        if allowed_orgs is not None:
            sum_qs = sum_qs.filter(meeting__organization_id__in=allowed_orgs)
        summaries = sum_qs[:15]

        dec_qs = MeetingDecision.objects.filter(
            Q(title__icontains=q) | Q(description__icontains=q)
        ).select_related("meeting")
        if allowed_orgs is not None:
            dec_qs = dec_qs.filter(meeting__organization_id__in=allowed_orgs)
        decisions = dec_qs[:15]

        ai_qs = ActionItem.objects.filter(
            Q(title__icontains=q) | Q(description__icontains=q)
        ).select_related("meeting")
        if allowed_orgs is not None:
            ai_qs = ai_qs.filter(meeting__organization_id__in=allowed_orgs)
        action_items = ai_qs[:15]

        spk_qs = Speaker.objects.filter(
            Q(display_name__icontains=q) | Q(speaker_label__icontains=q)
        ).select_related("meeting")
        if allowed_orgs is not None:
            spk_qs = spk_qs.filter(meeting__organization_id__in=allowed_orgs)
        speakers = spk_qs[:15]

        total = (
            meetings.count()
            + segments.count()
            + summaries.count()
            + decisions.count()
            + action_items.count()
            + speakers.count()
        )
        SearchHistory.objects.create(
            user=user,
            query=q,
            filters={"organization": org_id, "workspace": ws_id, "date_from": date_from, "date_to": date_to},
            result_count=total,
        )

        return Response(
            {
                "query": q,
                "total_results": total,
                "meetings": [
                    {
                        "id": str(m.id),
                        "title": m.title,
                        "status": m.status,
                        "scheduled_start": m.scheduled_start.isoformat(),
                    }
                    for m in meetings
                ],
                "transcript_segments": [
                    {
                        "id": str(s.id),
                        "meeting_id": str(s.transcription.meeting_id),
                        "meeting_title": s.transcription.meeting.title,
                        "speaker": s.speaker.display_name if s.speaker else s.speaker_label,
                        "start_time": s.start_time,
                        "end_time": s.end_time,
                        "text": s.text,
                    }
                    for s in segments
                ],
                "summaries": [
                    {
                        "id": str(sv.id),
                        "meeting_id": str(sv.meeting_id),
                        "meeting_title": sv.meeting.title,
                        "executive_summary": sv.executive_summary[:280],
                    }
                    for sv in summaries
                ],
                "decisions": [
                    {
                        "id": str(d.id),
                        "meeting_id": str(d.meeting_id),
                        "meeting_title": d.meeting.title,
                        "title": d.title,
                        "status": d.status,
                    }
                    for d in decisions
                ],
                "action_items": [
                    {
                        "id": str(a.id),
                        "meeting_id": str(a.meeting_id),
                        "meeting_title": a.meeting.title,
                        "title": a.title,
                        "priority": a.priority,
                        "review_status": a.review_status,
                    }
                    for a in action_items
                ],
                "speakers": [
                    {
                        "id": str(sp.id),
                        "meeting_id": str(sp.meeting_id),
                        "meeting_title": sp.meeting.title,
                        "display_name": sp.display_name,
                    }
                    for sp in speakers
                ],
            }
        )


class SearchHistoryView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        history = SearchHistory.objects.filter(user=request.user)[:30]
        return Response(SearchHistorySerializer(history, many=True).data)


class SavedSearchViewSet(viewsets.ModelViewSet):
    serializer_class = SavedSearchSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return SavedSearch.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)
