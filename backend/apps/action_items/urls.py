from django.urls import include, path
from rest_framework.routers import DefaultRouter

from apps.action_items.views import ActionItemViewSet

router = DefaultRouter()
router.register("", ActionItemViewSet, basename="action-items")

urlpatterns = [
    path("", include(router.urls)),
]
