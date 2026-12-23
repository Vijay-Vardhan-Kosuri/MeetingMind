from django.core.cache import cache
from django.db import connection
from django.utils import timezone
from rest_framework import permissions, status, viewsets
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.core.models import SystemConfiguration
from apps.core.serializers import SystemConfigurationSerializer
from apps.rbac.permissions import HasPermission


class HealthCheckView(APIView):
    """Public health check endpoint verifying database and cache connectivity."""

    permission_classes = [permissions.AllowAny]
    authentication_classes = []

    def get(self, request):
        db_ok = True
        try:
            with connection.cursor() as cursor:
                cursor.execute("SELECT 1")
                cursor.fetchone()
        except Exception:
            db_ok = False

        cache_ok = True
        try:
            cache.set("health_ping", "pong", 5)
            cache_ok = cache.get("health_ping") == "pong"
        except Exception:
            cache_ok = False

        overall = db_ok and cache_ok
        return Response(
            {
                "status": "healthy" if overall else "degraded",
                "database": "ok" if db_ok else "error",
                "cache": "ok" if cache_ok else "error",
                "timestamp": timezone.now().isoformat(),
            },
            status=status.HTTP_200_OK if overall else status.HTTP_503_SERVICE_UNAVAILABLE,
        )


class SystemConfigurationViewSet(viewsets.ModelViewSet):
    """Manage platform-level system configurations (Super Admin only)."""

    queryset = SystemConfiguration.objects.all()
    serializer_class = SystemConfigurationSerializer
    permission_classes = [permissions.IsAuthenticated, HasPermission]
    required_permission = "system.configure"
    filterset_fields = ["category", "value_type"]
    search_fields = ["key", "description"]

    def perform_create(self, serializer):
        serializer.save(updated_by=self.request.user)

    def perform_update(self, serializer):
        serializer.save(updated_by=self.request.user)
