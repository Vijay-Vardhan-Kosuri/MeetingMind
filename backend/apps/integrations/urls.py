from django.urls import path

from apps.integrations.views import AIProviderStatusView

urlpatterns = [
    path("status/", AIProviderStatusView.as_view(), name="ai-provider-status"),
]
