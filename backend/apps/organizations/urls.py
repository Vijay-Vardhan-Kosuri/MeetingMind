from django.urls import include, path
from rest_framework.routers import DefaultRouter

from apps.organizations.views import (
    MyInvitationsView,
    OrganizationViewSet,
    RespondInvitationView,
)

router = DefaultRouter()
router.register("", OrganizationViewSet, basename="organizations")

urlpatterns = [
    path("invitations/mine/", MyInvitationsView.as_view(), name="my-invitations"),
    path("invitations/<str:token>/respond/", RespondInvitationView.as_view(), name="respond-invitation"),
    path("", include(router.urls)),
]
