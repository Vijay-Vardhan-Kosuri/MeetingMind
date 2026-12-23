from celery import shared_task
from django.utils import timezone

from apps.organizations.models import Invitation


@shared_task
def expire_pending_invitations_task():
    updated = Invitation.objects.filter(status="pending", expires_at__lte=timezone.now()).update(
        status="expired"
    )
    return {"expired_count": updated}
