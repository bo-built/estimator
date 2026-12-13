from django.utils.termcolors import make_style
from django.core.management.base import BaseCommand

from usermanager.services import (
    scrub_demo_users
)

INFO_STYLE = blue_style = make_style(fg="blue", opts=("bold",))


class Command(BaseCommand):
    help = "Scrubs expired users from the database"

    def handle(self, *args, **options):
        self.stdout.write(INFO_STYLE("Removing expired users..."))
        count = scrub_demo_users(force_all=True)
        self.stdout.write(self.style.SUCCESS(f"Done! Removed {count} users"))
