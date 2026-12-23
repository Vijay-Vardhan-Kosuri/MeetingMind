from django.urls import include, path
from rest_framework.routers import DefaultRouter

from apps.rbac.views import (
    PermissionListView,
    RoleAssignmentHistoryView,
    RoleViewSet,
    UserRoleManagementView,
)

router = DefaultRouter()
router.register("roles", RoleViewSet, basename="rbac-roles")

urlpatterns = [
    path("permissions/", PermissionListView.as_view(), name="rbac-permissions"),
    path("user-roles/", UserRoleManagementView.as_view(), name="rbac-user-roles"),
    path("history/", RoleAssignmentHistoryView.as_view(), name="rbac-history"),
    path("", include(router.urls)),
]
