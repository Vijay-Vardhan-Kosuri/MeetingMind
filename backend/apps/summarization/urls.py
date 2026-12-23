from django.urls import include, path
from rest_framework.routers import DefaultRouter

from apps.summarization.views import SummaryVersionViewSet

router = DefaultRouter()
router.register("", SummaryVersionViewSet, basename="summaries")

urlpatterns = [
    path("", include(router.urls)),
]
