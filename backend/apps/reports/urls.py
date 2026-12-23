from django.urls import include, path
from rest_framework.routers import DefaultRouter

from apps.reports.views import ExportJobViewSet

router = DefaultRouter()
router.register("", ExportJobViewSet, basename="reports")

urlpatterns = [
    path("", include(router.urls)),
]
