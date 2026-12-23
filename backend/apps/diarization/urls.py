from django.urls import include, path
from rest_framework.routers import DefaultRouter

from apps.diarization.views import SpeakerViewSet

router = DefaultRouter()
router.register("speakers", SpeakerViewSet, basename="speakers")

urlpatterns = [
    path("", include(router.urls)),
]
