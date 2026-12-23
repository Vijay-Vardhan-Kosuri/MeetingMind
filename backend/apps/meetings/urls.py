from django.urls import include, path
from rest_framework.routers import DefaultRouter

from apps.meetings.views import MeetingViewSet

router = DefaultRouter()
router.register("", MeetingViewSet, basename="meetings")

urlpatterns = [
    path("", include(router.urls)),
]
