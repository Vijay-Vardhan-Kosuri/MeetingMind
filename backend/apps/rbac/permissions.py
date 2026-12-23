from rest_framework.permissions import BasePermission

from apps.rbac.services import RBACService


class HasPermission(BasePermission):
    """DRF permission checking `view.required_permission` against DB-backed RBAC."""

    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated or not request.user.is_active:
            return False

        required = getattr(view, "required_permission", None)
        if not required:
            return True

        org_id = (
            request.headers.get("X-Organization-Id")
            or request.query_params.get("organization_id")
            or request.data.get("organization_id")
            if isinstance(getattr(request, "data", None), dict)
            else request.headers.get("X-Organization-Id")
        )
        ws_id = (
            request.headers.get("X-Workspace-Id")
            or request.query_params.get("workspace_id")
            or (request.data.get("workspace_id") if isinstance(getattr(request, "data", None), dict) else None)
        )
        return RBACService.has_permission(
            request.user, required, organization_id=org_id, workspace_id=ws_id
        )


def require_permission(permission_code: str):
    """Factory returning a DRF BasePermission class for a specific permission code."""

    class _Permission(BasePermission):
        def has_permission(self, request, view):
            if not request.user or not request.user.is_authenticated or not request.user.is_active:
                return False
            org_id = request.headers.get("X-Organization-Id") or request.query_params.get("organization_id")
            ws_id = request.headers.get("X-Workspace-Id") or request.query_params.get("workspace_id")
            return RBACService.has_permission(
                request.user, permission_code, organization_id=org_id, workspace_id=ws_id
            )

    return _Permission
