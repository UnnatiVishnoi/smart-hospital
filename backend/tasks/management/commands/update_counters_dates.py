from django.core.management.base import BaseCommand
from tasks.updateCalendarDates import update_calendar_counters

class Command(BaseCommand):
    help = 'Run counter date updates (manual cron)'

    def handle(self, *args, **options):
        self.stdout.write("Running update_calendar_counters cron...")
        try:
            update_calendar_counters()
            self.stdout.write(self.style.SUCCESS("Cron completed successfully."))
        except Exception as e:
            self.stdout.write(self.style.ERROR(f"Error running cron: {str(e)}"))
