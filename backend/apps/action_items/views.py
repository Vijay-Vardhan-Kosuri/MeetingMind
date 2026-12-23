from django.contrib.auth import get_user_model
from django.db import transaction
from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.action_items.models import ActionItem, ActionItemHistory
from apps.action_items.serializers import ActionItemSerializer
from apps.action_items.services import ActionItemExtractionService
from apps.meetings.models import Meeting
from apps.organizations.models import OrganizationMembership
from apps.rbac.services import RBACService
from apps.transcription.models import Transcription

User = get_user_model()


class ActionItemViewSet(viewsets.ModelViewSet):
    serializer_class = ActionItemSerializer
    permission_classes = [permissions.IsAuthenticated]
    filterset_fields = ["meeting", "review_status", "priority", "is_owner_uncertain", "is_duplicate"]
    search_fields = ["title", "description", "mentioned_assignee_name"]

    def get_queryset(self):
        user = self.request.user
        qs = ActionItem.objects.select_related("meeting", "confirmed_assignee").prefetch_related("history")
        if user.is_superuser:
            return qs
        org_ids = OrganizationMembership.objects.filter(
            user=user, is_active=True
        ).values_list("organization_id", flat=True)
        return qs.filter(meeting__organization_id__in=org_ids)

    def perform_create(self, serializer):
        item = serializer.save(is_owner_uncertain=not bool(serializer.validated_data.get("confirmed_assignee")))
        ActionItemHistory.objects.create(
            action_item=item, actor=self.request.user, action="created_manually"
        )

    @action(detail=False, methods=["post"])
    def extract(self, request):
        meeting_id = request.data.get("meeting")
        meeting = Meeting.objects.filter(id=meeting_id).first()
        if not meeting:
            return Response({"detail": "Meeting not found."}, status=status.HTTP_404_NOT_FOUND)
        if not RBACService.has_permission(
            request.user,
            "action_item.review",
            organization_id=meeting.organization_id,
            workspace_id=meeting.workspace_id,
        ):
            return Response({"detail": "Permission denied."}, status=status.HTTP_403_FORBIDDEN)
        transcript = Transcription.objects.filter(meeting=meeting, is_current=True).first()
        if not transcript:
            return Response(
                {"detail": "No completed transcription found."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        try:
            items = ActionItemExtractionService.extract_from_transcription(
                meeting=meeting, transcription=transcript, actor=request.user
            )
        except Exception as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_502_BAD_GATEWAY)
        return Response(ActionItemSerializer(items, many=True).data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=["post"])
    @transaction.atomic
    def approve(self, request, pk=None):
        item = self.get_object()
        meeting = item.meeting
        if not RBACService.has_permission(
            request.user,
            "action_item.review",
            organization_id=meeting.organization_id,
            workspace_id=meeting.workspace_id,
        ):
            return Response({"detail": "Permission denied."}, status=status.HTTP_403_FORBIDDEN)

        assignee_id = request.data.get("confirmed_assignee")
        deadline = request.data.get("confirmed_deadline") or item.suggested_deadline
        create_task = bool(request.data.get("create_task", True))

        if assignee_id:
            item.confirmed_assignee_id = assignee_id
            item.is_owner_uncertain = False
        if deadline:
            item.confirmed_deadline = deadline
        item.reviewed_by = request.user
        item.review_status = "converted" if create_task else "approved"

        if create_task and not item.linked_task_id:
            from apps.tasks.models import Task

            task = Task.objects.create(
                organization=meeting.organization,
                workspace=meeting.workspace,
                meeting=meeting,
                action_item_id=item.id,
                title=item.title,
                description=item.description,
                assignee_id=item.confirmed_assignee_id,
                created_by=request.user,
                priority=item.priority,
                due_date=item.confirmed_deadline,
                status="pending",
            )
            item.linked_task_id = task.id
            if task.assignee:
                from apps.notifications.services import NotificationService

                NotificationService.notify(
                    user=task.assignee,
                    event_type="task_assigned",
                    title=f"New task assigned: {task.title}",
                    message=f"Assigned from meeting '{meeting.title}'.",
                    resource_type="Task",
                    resource_id=str(task.id),
                )

        item.save()
        ActionItemHistory.objects.create(
            action_item=item,
            actor=request.user,
            action="approved",
            details={"linked_task_id": str(item.linked_task_id) if item.linked_task_id else None},
        )
        return Response(ActionItemSerializer(item).data)

    @action(detail=True, methods=["post"])
    def reject(self, request, pk=None):
        item = self.get_object()
        meeting = item.meeting
        if not RBACService.has_permission(
            request.user,
            "action_item.review",
            organization_id=meeting.organization_id,
            workspace_id=meeting.workspace_id,
        ):
            return Response({"detail": "Permission denied."}, status=status.HTTP_403_FORBIDDEN)
        item.review_status = "rejected"
        item.reviewed_by = request.user
        item.save(update_fields=["review_status", "reviewed_by", "updated_at"])
        ActionItemHistory.objects.create(
            action_item=item, actor=request.user, action="rejected"
        )
        return Response(ActionItemSerializer(item).data)
