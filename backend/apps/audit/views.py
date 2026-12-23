from rest_framework import permissions, viewsets

from apps.audit.models import AuditLog
from apps.audit.serializers import AuditLogSerializer
from apps.organizations.models import OrganizationMembership
from apps.rbac.permissions import HasPermission


class AuditLogViewSet(viewsets.ReadOnlyModelViewSet):
    """Read-only audit log endpoint enforced by `audit.view` and org isolation."""

    serializer_class = AuditLogSerializer
    permission_classes = [permissions.IsAuthenticated, HasPermission]
    required_permission = "audit.view"
    filterset_fields = ["action", "resource_type", "organization_id", "workspace_id"]
    search_fields = ["action", "resource_type", "resource_id", "actor__email"]
    ordering_fields = ["created_at", "action"]

    def get_queryset(self):
        user = self.request.user
        qs = AuditLog.objects.select_related("actor")
        if user.is_superuser:
            return qs
        org_ids = OrganizationMembership.objects.filter(
            user=user, is_active=True
        ).values_list("organization_id", flat=True)
        return qs.filter(organization_id__in=org_ids)
