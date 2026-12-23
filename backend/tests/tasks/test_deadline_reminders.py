from datetime import timedelta

import pytest
from django.utils import timezone

from apps.notifications.models import Notification
from apps.tasks.models import Task
from apps.tasks.tasks import send_deadline_reminders_task


@pytest.mark.django_db
def test_deadline_reminder_task_notifies_upcoming_and_overdue(org_setup):
    owner, org, ws = org_setup
    tomorrow = timezone.localdate() + timedelta(days=1)
    yesterday = timezone.localdate() - timedelta(days=1)
    Task.objects.create(organization=org, workspace=ws, assignee=owner, title="Due Tomorrow", due_date=tomorrow)
    Task.objects.create(organization=org, workspace=ws, assignee=owner, title="Overdue", due_date=yesterday)
    res = send_deadline_reminders_task()
    assert res["reminders_sent"] == 2
    assert Notification.objects.filter(user=owner).count() == 2
