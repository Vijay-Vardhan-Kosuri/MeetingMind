import pytest
from django.core.management import call_command

from apps.meetings.models import Meeting
from apps.organizations.models import Organization
from apps.tasks.models import Task


@pytest.mark.django_db
def test_seed_data_command_is_idempotent():
    call_command("seed_data")
    org_count = Organization.objects.count()
    meeting_count = Meeting.objects.count()
    task_count = Task.objects.count()

    assert org_count >= 2
    assert meeting_count >= 2
    assert task_count >= 2

    # Running a second time should not duplicate seeded records
    call_command("seed_data")
    assert Organization.objects.count() == org_count
    assert Meeting.objects.count() == meeting_count
    assert Task.objects.count() == task_count
