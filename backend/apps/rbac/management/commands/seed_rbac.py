from django.core.management.base import BaseCommand

from apps.rbac.services import RBACService


class Command(BaseCommand):
    help = "Seed default MeetingMind RBAC roles and permissions."

    def handle(self, *args, **options):
        RBACService.seed_defaults()
        self.stdout.write(self.style.SUCCESS("Successfully seeded RBAC roles and permissions."))
