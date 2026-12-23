from datetime import timedelta

from celery import shared_task
from django.utils import timezone

from apps.reports.models import ExportJob


@shared_task
def cleanup_expired_exports_task():
    cutoff = timezone.now() - timedelta(days=7)
    deleted, _ = ExportJob.objects.filter(created_at__lt=cutoff).delete()
    return {"deleted_exports": deleted}
