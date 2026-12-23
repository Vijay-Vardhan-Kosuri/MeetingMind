from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path
from drf_spectacular.views import SpectacularAPIView, SpectacularRedocView, SpectacularSwaggerView

from apps.core.views import HealthCheckView

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/v1/health/", HealthCheckView.as_view(), name="health-check"),
    path("api/v1/schema/", SpectacularAPIView.as_view(), name="schema"),
    path("api/v1/docs/", SpectacularSwaggerView.as_view(url_name="schema"), name="swagger-ui"),
    path("api/v1/redoc/", SpectacularRedocView.as_view(url_name="schema"), name="redoc"),
    path("api/v1/auth/", include("apps.accounts.urls")),
    path("api/v1/rbac/", include("apps.rbac.urls")),
    path("api/v1/organizations/", include("apps.organizations.urls")),
    path("api/v1/workspaces/", include("apps.workspaces.urls")),
    path("api/v1/meetings/", include("apps.meetings.urls")),
    path("api/v1/recordings/", include("apps.recordings.urls")),
    path("api/v1/transcriptions/", include("apps.transcription.urls")),
    path("api/v1/diarization/", include("apps.diarization.urls")),
    path("api/v1/summaries/", include("apps.summarization.urls")),
    path("api/v1/action-items/", include("apps.action_items.urls")),
    path("api/v1/tasks/", include("apps.tasks.urls")),
    path("api/v1/calendar/", include("apps.scheduling.urls")),
    path("api/v1/search/", include("apps.search.urls")),
    path("api/v1/analytics/", include("apps.analytics.urls")),
    path("api/v1/notifications/", include("apps.notifications.urls")),
    path("api/v1/reports/", include("apps.reports.urls")),
    path("api/v1/audit/", include("apps.audit.urls")),
    path("api/v1/integrations/", include("apps.integrations.urls")),
    path("api/v1/system/", include("apps.core.urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
