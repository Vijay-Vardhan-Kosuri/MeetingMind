from django.db.models import Count, Sum
from django.db.models.functions import TruncDate
from django.utils import timezone
from rest_framework import permissions
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.diarization.models import Speaker
from apps.meetings.models import Meeting
from apps.organizations.models import OrganizationMembership
from apps.recordings.models import MeetingRecording
from apps.tasks.models import Task
from apps.transcription.models import Transcription


class AnalyticsOverviewView(APIView):
    """Calculates real-time analytics from persisted database records."""

    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        user = request.user
        org_id = request.query_params.get("organization")
        ws_id = request.query_params.get("workspace")
        date_from = request.query_params.get("date_from")
        date_to = request.query_params.get("date_to")
        scope = request.query_params.get("scope", "organization")

        if user.is_superuser:
            allowed_orgs = None
        else:
            allowed_orgs = list(
                OrganizationMembership.objects.filter(user=user, is_active=True).values_list(
                    "organization_id", flat=True
                )
            )

        meetings_qs = Meeting.objects.all()
        tasks_qs = Task.objects.all()
        rec_qs = MeetingRecording.objects.filter(upload_status="completed")

        if allowed_orgs is not None:
            meetings_qs = meetings_qs.filter(organization_id__in=allowed_orgs)
            tasks_qs = tasks_qs.filter(organization_id__in=allowed_orgs)
            rec_qs = rec_qs.filter(meeting__organization_id__in=allowed_orgs)

        if org_id:
            meetings_qs = meetings_qs.filter(organization_id=org_id)
            tasks_qs = tasks_qs.filter(organization_id=org_id)
            rec_qs = rec_qs.filter(meeting__organization_id=org_id)
        if ws_id:
            meetings_qs = meetings_qs.filter(workspace_id=ws_id)
            tasks_qs = tasks_qs.filter(workspace_id=ws_id)
            rec_qs = rec_qs.filter(meeting__workspace_id=ws_id)
        if scope == "personal":
            meetings_qs = meetings_qs.filter(participants__user=user).distinct()
            tasks_qs = tasks_qs.filter(assignee=user)
        if date_from:
            meetings_qs = meetings_qs.filter(scheduled_start__date__gte=date_from)
            tasks_qs = tasks_qs.filter(created_at__date__gte=date_from)
        if date_to:
            meetings_qs = meetings_qs.filter(scheduled_start__date__lte=date_to)
            tasks_qs = tasks_qs.filter(created_at__date__lte=date_to)

        total_meetings = meetings_qs.count()
        conducted_meetings = meetings_qs.filter(
            status__in=["recording_uploaded", "queued", "processing", "transcription_completed", "analysis_completed"]
        ).count()
        total_duration_seconds = rec_qs.aggregate(total=Sum("duration_seconds"))["total"] or 0.0

        transcribed_count = (
            Transcription.objects.filter(meeting__in=meetings_qs, status="completed")
            .values("meeting_id")
            .distinct()
            .count()
        )
        transcription_rate = round((transcribed_count / total_meetings) * 100, 1) if total_meetings else 0.0

        total_tasks = tasks_qs.count()
        completed_tasks = tasks_qs.filter(status="completed").count()
        pending_tasks = tasks_qs.filter(status__in=["pending", "accepted", "in_progress", "blocked"]).count()
        overdue_tasks = (
            tasks_qs.filter(due_date__lt=timezone.localdate())
            .exclude(status__in=["completed", "cancelled"])
            .count()
        )

        # Average task completion time in hours
        completed_with_times = tasks_qs.filter(status="completed", completed_at__isnull=False)
        avg_hours = 0.0
        if completed_with_times.exists():
            deltas = [
                (t.completed_at - t.created_at).total_seconds() / 3600.0
                for t in completed_with_times[:500]
            ]
            avg_hours = round(sum(deltas) / len(deltas), 2)

        # Activity trends by date
        trends = list(
            meetings_qs.annotate(date=TruncDate("scheduled_start"))
            .values("date")
            .annotate(meetings=Count("id"))
            .order_by("date")[:30]
        )
        activity_trends = [
            {"date": t["date"].isoformat() if t["date"] else "", "meetings": t["meetings"]}
            for t in trends
        ]

        # Speaker participation top 10
        speaker_stats = list(
            Speaker.objects.filter(meeting__in=meetings_qs)
            .values("display_name")
            .annotate(
                total_seconds=Sum("total_speaking_seconds"),
                segments=Sum("segment_count"),
            )
            .order_by("-total_seconds")[:10]
        )

        # Task status breakdown
        task_breakdown = list(
            tasks_qs.values("status").annotate(count=Count("id")).order_by("status")
        )

        return Response(
            {
                "summary": {
                    "total_meetings": total_meetings,
                    "meetings_conducted": conducted_meetings,
                    "total_recording_seconds": round(float(total_duration_seconds), 2),
                    "transcription_completion_rate": transcription_rate,
                    "tasks_generated": total_tasks,
                    "tasks_completed": completed_tasks,
                    "pending_tasks": pending_tasks,
                    "overdue_tasks": overdue_tasks,
                    "avg_task_completion_hours": avg_hours,
                },
                "activity_trends": activity_trends,
                "speaker_participation": speaker_stats,
                "task_breakdown": task_breakdown,
            }
        )
