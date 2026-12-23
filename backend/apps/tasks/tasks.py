from datetime import timedelta

from celery import shared_task
from django.utils import timezone

from apps.notifications.services import NotificationService
from apps.tasks.models import Task


@shared_task
def send_deadline_reminders_task():
    today = timezone.localdate()
    upcoming = today + timedelta(days=1)

    upcoming_tasks = Task.objects.filter(
        due_date=upcoming,
        assignee__isnull=False,
        reminder_sent_at__isnull=True,
    ).exclude(status__in=["completed", "cancelled"])

    sent = 0
    for task in upcoming_tasks:
        NotificationService.notify(
            user=task.assignee,
            event_type="upcoming_deadline",
            title=f"Upcoming deadline tomorrow: {task.title}",
            message=f"Task '{task.title}' is due on {task.due_date}.",
            resource_type="Task",
            resource_id=str(task.id),
        )
        task.reminder_sent_at = timezone.now()
        task.save(update_fields=["reminder_sent_at", "updated_at"])
        sent += 1

    overdue_tasks = Task.objects.filter(
        due_date__lt=today,
        assignee__isnull=False,
    ).exclude(status__in=["completed", "cancelled"])

    for task in overdue_tasks:
        NotificationService.notify(
            user=task.assignee,
            event_type="overdue_task",
            title=f"Overdue task: {task.title}",
            message=f"Task '{task.title}' was due on {task.due_date}.",
            resource_type="Task",
            resource_id=str(task.id),
        )
        sent += 1

    return {"reminders_sent": sent}
