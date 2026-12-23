from django.urls import include, path
from rest_framework.routers import DefaultRouter

from apps.recordings.views import RecordingViewSet

router = DefaultRouter()
router.register("", RecordingViewSet, basename="recordings")

urlpatterns = [
    path("", include(router.urls)),
]
