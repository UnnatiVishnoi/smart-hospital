from django.core.management.base import BaseCommand
from tasks.create_initial_data import create_initial_data

class Command(BaseCommand):
    help = 'Create initial data (roles, fixed types)'

    def handle(self, *args, **options):
        self.stdout.write("Creating initial data...")
        try:
            create_initial_data()
            self.stdout.write(self.style.SUCCESS("Initial data created successfully."))
        except Exception as e:
            self.stdout.write(self.style.ERROR(f"Error creating initial data: {str(e)}"))

        self.stdout.write("------------------------------------------")