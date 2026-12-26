from django.core.management.base import BaseCommand
from tasks.counterCron import update_counter

class Command(BaseCommand):
    help = 'Run counter updates (manual cron)'

    def handle(self, *args, **options):
        self.stdout.write("Running update_counter cron...")
        try:
            update_counter()
            self.stdout.write(self.style.SUCCESS("Cron completed successfully."))
        except Exception as e:
            self.stdout.write(self.style.ERROR(f"Error running cron: {str(e)}"))
