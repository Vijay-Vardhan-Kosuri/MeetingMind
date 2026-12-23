from django.urls import include, path
from rest_framework.routers import DefaultRouter

from apps.scheduling.views import CalendarEventViewSet, UnifiedCalendarView

router = DefaultRouter()
router.register("events", CalendarEventViewSet, basename="calendar-events")

urlpatterns = [
    path("feed/", UnifiedCalendarView.as_view(), name="calendar-feed"),
    path("", include(router.urls)),
]
