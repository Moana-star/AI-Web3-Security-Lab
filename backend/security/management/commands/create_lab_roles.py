from django.contrib.auth.models import Group
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = "Create the standard researcher, analyst and admin role groups."

    def handle(self, *args, **options):
        for name in ("researcher", "analyst", "admin"):
            group, created = Group.objects.get_or_create(name=name)
            action = "created" if created else "already exists"
            self.stdout.write(self.style.SUCCESS(f"{name}: {action}"))
