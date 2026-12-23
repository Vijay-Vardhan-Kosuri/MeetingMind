from django.urls import include, path
from rest_framework.routers import DefaultRouter

from apps.core.views import SystemConfigurationViewSet

router = DefaultRouter()
router.register("configurations", SystemConfigurationViewSet, basename="system-configuration")

urlpatterns = [
    path("", include(router.urls)),
]
