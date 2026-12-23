from django.urls import include, path
from rest_framework.routers import DefaultRouter

from apps.transcription.views import TranscriptionViewSet

router = DefaultRouter()
router.register("", TranscriptionViewSet, basename="transcriptions")

urlpatterns = [
    path("", include(router.urls)),
]
