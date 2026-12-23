import os

from celery import Celery
from celery.schedules import crontab

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

app = Celery("meetingmind")
app.config_from_object("django.conf:settings", namespace="CELERY")
app.autodiscover_tasks()

app.conf.beat_schedule = {
    "send-upcoming-deadline-reminders": {
        "task": "apps.tasks.tasks.send_deadline_reminders_task",
        "schedule": crontab(minute="*/30"),
    },
    "cleanup-expired-export-jobs": {
        "task": "apps.reports.tasks.cleanup_expired_exports_task",
        "schedule": crontab(hour=2, minute=0),
    },
    "cleanup-expired-invitations": {
        "task": "apps.organizations.tasks.expire_pending_invitations_task",
        "schedule": crontab(hour=3, minute=0),
    },
}
