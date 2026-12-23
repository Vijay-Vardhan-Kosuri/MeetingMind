from django.conf import settings
from django.db import models

from apps.core.models import TimestampedModel


class SearchHistory(TimestampedModel):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="search_history"
    )
    query = models.CharField(max_length=255)
    filters = models.JSONField(default=dict, blank=True)
    result_count = models.PositiveIntegerField(default=0)

    class Meta:
        db_table = "search_history"
        ordering = ["-created_at"]


class SavedSearch(TimestampedModel):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="saved_searches"
    )
    name = models.CharField(max_length=120)
    query = models.CharField(max_length=255)
    filters = models.JSONField(default=dict, blank=True)

    class Meta:
        db_table = "saved_searches"
        ordering = ["-created_at"]
