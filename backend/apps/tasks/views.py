from django.contrib.auth import get_user_model
from django.db import transaction
from django.utils import timezone
from rest_framework import parsers, permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.audit.services import AuditService
from apps.notifications.services import NotificationService
from apps.organizations.models import OrganizationMembership
from apps.rbac.services import RBACService
from apps.tasks.models import Task, TaskAssignment, TaskAttachment, TaskHistory
from apps.tasks.serializers import (
    TaskAttachmentSerializer,
    TaskCommentSerializer,
    TaskSerializer,
)
from apps.workspaces.models import Workspace

User = get_user_model()


class TaskViewSet(viewsets.ModelViewSet):
    serializer_class = TaskSerializer
    permission_classes = [permissions.IsAuthenticated]
    filterset_fields = ["organization", "workspace", "meeting", "assignee", "status", "priority"]
    search_fields = ["title", "description"]
    ordering_fields = ["due_date", "priority", "created_at", "status"]

    def get_queryset(self):
        user = self.request.user
        qs = Task.objects.select_related(
            "organization", "workspace", "meeting", "assignee", "created_by"
        ).prefetch_related("comments__author", "attachments", "history__actor")
        if user.is_superuser:
            return qs
        org_ids = OrganizationMembership.objects.filter(
            user=user, is_active=True
        ).values_list("organization_id", flat=True)
        qs = qs.filter(organization_id__in=org_ids)

        scope = self.request.query_params.get("scope")
        if scope == "mine":
            qs = qs.filter(assignee=user)
        elif scope == "created":
            qs = qs.filter(created_by=user)
        elif scope == "overdue":
            qs = qs.filter(due_date__lt=timezone.localdate()).exclude(
                status__in=["completed", "cancelled"]
            )
        return qs

    @transaction.atomic
    def create(self, request, *args, **kwargs):
        ws = Workspace.objects.filter(id=request.data.get("workspace")).first()
        if not ws:
            return Response({"detail": "Workspace not found."}, status=status.HTTP_404_NOT_FOUND)
        if not RBACService.has_permission(
            request.user, "task.create", organization_id=ws.organization_id, workspace_id=ws.id
        ):
            return Response({"detail": "Permission denied."}, status=status.HTTP_403_FORBIDDEN)

        data = request.data.copy()
        data["organization"] = str(ws.organization_id)
        serializer = self.get_serializer(data=data)
        serializer.is_valid(raise_exception=True)
        task = serializer.save(created_by=request.user)
        TaskHistory.objects.create(
            task=task, actor=request.user, action="created", new_value=task.status
        )
        if task.assignee:
            TaskAssignment.objects.create(
                task=task, assigned_to=task.assignee, assigned_by=request.user
            )
            NotificationService.notify(
                user=task.assignee,
                event_type="task_assigned",
                title=f"New task assigned: {task.title}",
                message="You have been assigned a new task.",
                resource_type="Task",
                resource_id=str(task.id),
            )
        AuditService.log(
            actor=request.user,
            action="task.created",
            resource_type="Task",
            resource_id=str(task.id),
            organization_id=task.organization_id,
            workspace_id=task.workspace_id,
        )
        return Response(self.get_serializer(task).data, status=status.HTTP_201_CREATED)

    def update(self, request, *args, **kwargs):
        task = self.get_object()
        is_assignee = task.assignee_id == request.user.id
        has_update = RBACService.has_permission(
            request.user,
            "task.update",
            organization_id=task.organization_id,
            workspace_id=task.workspace_id,
        )
        if not (has_update or is_assignee):
            return Response({"detail": "Permission denied."}, status=status.HTTP_403_FORBIDDEN)

        old_status = task.status
        resp = super().update(request, *args, **kwargs)
        task.refresh_from_db()
        if old_status != task.status:
            if task.status == "completed":
                task.completed_at = timezone.now()
                task.save(update_fields=["completed_at", "updated_at"])
                if task.created_by and task.created_by != request.user:
                    NotificationService.notify(
                        user=task.created_by,
                        event_type="task_completed",
                        title=f"Task completed: {task.title}",
                        message=f"{request.user.full_name} marked the task as completed.",
                        resource_type="Task",
                        resource_id=str(task.id),
                    )
            TaskHistory.objects.create(
                task=task,
                actor=request.user,
                action="status_changed",
                old_value=old_status,
                new_value=task.status,
            )
            AuditService.log(
                actor=request.user,
                action="task.status_changed",
                resource_type="Task",
                resource_id=str(task.id),
                organization_id=task.organization_id,
                metadata={"old_status": old_status, "new_status": task.status},
            )
            return Response(TaskSerializer(task).data)
        return resp

    def destroy(self, request, *args, **kwargs):
        task = self.get_object()
        if not RBACService.has_permission(
            request.user,
            "task.delete",
            organization_id=task.organization_id,
            workspace_id=task.workspace_id,
        ):
            return Response({"detail": "Permission denied."}, status=status.HTTP_403_FORBIDDEN)
        task.soft_delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

    @action(detail=True, methods=["post"])
    def assign(self, request, pk=None):
        task = self.get_object()
        if not RBACService.has_permission(
            request.user,
            "task.assign",
            organization_id=task.organization_id,
            workspace_id=task.workspace_id,
        ):
            return Response({"detail": "Permission denied."}, status=status.HTTP_403_FORBIDDEN)
        assignee_id = request.data.get("assignee")
        target = User.objects.filter(id=assignee_id).first()
        if not target:
            return Response({"detail": "Assignee user not found."}, status=status.HTTP_404_NOT_FOUND)
        old_assignee = task.assignee.email if task.assignee else "unassigned"
        task.assignee = target
        task.save(update_fields=["assignee", "updated_at"])
        TaskAssignment.objects.create(
            task=task,
            assigned_to=target,
            assigned_by=request.user,
            note=request.data.get("note", ""),
        )
        TaskHistory.objects.create(
            task=task,
            actor=request.user,
            action="reassigned",
            old_value=old_assignee,
            new_value=target.email,
        )
        NotificationService.notify(
            user=target,
            event_type="task_reassigned",
            title=f"Task assigned: {task.title}",
            message=f"Assigned to you by {request.user.full_name}.",
            resource_type="Task",
            resource_id=str(task.id),
        )
        AuditService.log(
            actor=request.user,
            action="task.assigned",
            resource_type="Task",
            resource_id=str(task.id),
            organization_id=task.organization_id,
            metadata={"assignee": target.email},
        )
        task = self.get_queryset().get(pk=task.pk)
        return Response(TaskSerializer(task).data)

    @action(detail=True, methods=["get", "post"])
    def comments(self, request, pk=None):
        task = self.get_object()
        if request.method == "GET":
            return Response(TaskCommentSerializer(task.comments.all(), many=True).data)
        serializer = TaskCommentSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        comment = serializer.save(task=task, author=request.user)
        return Response(TaskCommentSerializer(comment).data, status=status.HTTP_201_CREATED)

    @action(
        detail=True,
        methods=["get", "post"],
        parser_classes=[parsers.MultiPartParser, parsers.FormParser],
    )
    def attachments(self, request, pk=None):
        task = self.get_object()
        if request.method == "GET":
            return Response(TaskAttachmentSerializer(task.attachments.all(), many=True).data)
        uploaded = request.FILES.get("file")
        if not uploaded:
            return Response({"detail": "No file provided."}, status=status.HTTP_400_BAD_REQUEST)
        att = TaskAttachment.objects.create(
            task=task,
            uploaded_by=request.user,
            file=uploaded,
            file_name=uploaded.name,
            file_size=uploaded.size,
        )
        return Response(TaskAttachmentSerializer(att).data, status=status.HTTP_201_CREATED)
