from datetime import timedelta

from django.utils.dateparse import parse_datetime
from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.meetings.models import Meeting
from apps.organizations.models import OrganizationMembership
from apps.rbac.services import RBACService
from apps.scheduling.models import CalendarEvent
from apps.scheduling.serializers import CalendarEventSerializer
from apps.tasks.models import Task


class CalendarEventViewSet(viewsets.ModelViewSet):
    serializer_class = CalendarEventSerializer
    permission_classes = [permissions.IsAuthenticated]
    filterset_fields = ["organization", "workspace", "event_type"]

    def get_queryset(self):
        user = self.request.user
        qs = CalendarEvent.objects.all()
        if user.is_superuser:
            return qs
        org_ids = OrganizationMembership.objects.filter(
            user=user, is_active=True
        ).values_list("organization_id", flat=True)
        return qs.filter(organization_id__in=org_ids)

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)

    @action(detail=False, methods=["post"])
    def reschedule_meeting(self, request):
        meeting_id = request.data.get("meeting_id")
        new_start = parse_datetime(str(request.data.get("scheduled_start", "")))
        if not meeting_id or not new_start:
            return Response(
                {"detail": "meeting_id and valid scheduled_start are required."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        meeting = Meeting.objects.filter(id=meeting_id).first()
        if not meeting:
            return Response({"detail": "Meeting not found."}, status=status.HTTP_404_NOT_FOUND)
        if not RBACService.has_permission(
            request.user,
            "meeting.update",
            organization_id=meeting.organization_id,
            workspace_id=meeting.workspace_id,
        ):
            return Response({"detail": "Permission denied."}, status=status.HTTP_403_FORBIDDEN)
        meeting.scheduled_start = new_start
        meeting.scheduled_end = new_start + timedelta(minutes=meeting.duration_minutes)
        meeting.save(update_fields=["scheduled_start", "scheduled_end", "updated_at"])
        return Response({"detail": "Meeting rescheduled.", "scheduled_start": meeting.scheduled_start})


class UnifiedCalendarView(APIView):
    """Returns unified calendar feed of authorized meetings, task deadlines, and custom events."""

    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        user = request.user
        start = request.query_params.get("start")
        end = request.query_params.get("end")
        org_id = request.query_params.get("organization")

        if user.is_superuser:
            org_ids = None
        else:
            org_ids = list(
                OrganizationMembership.objects.filter(user=user, is_active=True).values_list(
                    "organization_id", flat=True
                )
            )

        meetings_qs = Meeting.objects.all()
        tasks_qs = Task.objects.filter(due_date__isnull=False).exclude(status="cancelled")
        events_qs = CalendarEvent.objects.all()

        if org_ids is not None:
            meetings_qs = meetings_qs.filter(organization_id__in=org_ids)
            tasks_qs = tasks_qs.filter(organization_id__in=org_ids)
            events_qs = events_qs.filter(organization_id__in=org_ids)
        if org_id:
            meetings_qs = meetings_qs.filter(organization_id=org_id)
            tasks_qs = tasks_qs.filter(organization_id=org_id)
            events_qs = events_qs.filter(organization_id=org_id)
        if start:
            meetings_qs = meetings_qs.filter(scheduled_start__gte=start)
            tasks_qs = tasks_qs.filter(due_date__gte=start[:10])
            events_qs = events_qs.filter(start_time__gte=start)
        if end:
            meetings_qs = meetings_qs.filter(scheduled_start__lte=end)
            tasks_qs = tasks_qs.filter(due_date__lte=end[:10])
            events_qs = events_qs.filter(start_time__lte=end)

        items = []
        for m in meetings_qs[:200]:
            end_dt = m.scheduled_end or (m.scheduled_start + timedelta(minutes=m.duration_minutes))
            items.append(
                {
                    "id": f"meeting-{m.id}",
                    "resource_id": str(m.id),
                    "type": "meeting",
                    "title": m.title,
                    "start": m.scheduled_start.isoformat(),
                    "end": end_dt.isoformat(),
                    "status": m.status,
                    "workspace_id": str(m.workspace_id),
                }
            )
        for t in tasks_qs[:200]:
            items.append(
                {
                    "id": f"task-{t.id}",
                    "resource_id": str(t.id),
                    "type": "task_deadline",
                    "title": f"Due: {t.title}",
                    "start": f"{t.due_date.isoformat()}T09:00:00Z",
                    "end": f"{t.due_date.isoformat()}T10:00:00Z",
                    "status": t.status,
                    "priority": t.priority,
                }
            )
        for ev in events_qs[:200]:
            items.append(
                {
                    "id": f"event-{ev.id}",
                    "resource_id": str(ev.id),
                    "type": ev.event_type,
                    "title": ev.title,
                    "start": ev.start_time.isoformat(),
                    "end": (ev.end_time or ev.start_time).isoformat(),
                    "timezone": ev.timezone,
                }
            )
        return Response(items)
