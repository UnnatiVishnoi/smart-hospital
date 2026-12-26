from django.core.management.base import BaseCommand
from tasks.updateBtStatus import update_bt_status

class Command(BaseCommand):
    help = 'Run work order status updates (manual cron)'

    def handle(self, *args, **options):
        self.stdout.write("Running update_bt_status cron...")
        try:
            update_bt_status()
            self.stdout.write(self.style.SUCCESS("Cron completed successfully."))
        except Exception as e:
            self.stdout.write(self.style.ERROR(f"Error running cron: {str(e)}"))
