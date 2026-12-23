from django.urls import include, path
from rest_framework.routers import DefaultRouter

from apps.search.views import GlobalSearchView, SavedSearchViewSet, SearchHistoryView

router = DefaultRouter()
router.register("saved", SavedSearchViewSet, basename="saved-searches")

urlpatterns = [
    path("", GlobalSearchView.as_view(), name="global-search"),
    path("history/", SearchHistoryView.as_view(), name="search-history"),
    path("", include(router.urls)),
]
