"""Create a new SmartHospital predictive maintenance snapshot for all equipment."""
from django.core.management.base import BaseCommand

from smart_hospital.services.prediction import DEFAULT_WINDOW_DAYS, run_predictions


class Command(BaseCommand):
    help = 'Run the interpretable statistical predictive maintenance analysis.'

    def add_arguments(self, parser):
        parser.add_argument('--window-days', type=int, default=DEFAULT_WINDOW_DAYS)
        parser.add_argument('--force', action='store_true', help='Ignore the 10-minute cooldown')

    def handle(self, *args, **options):
        result = run_predictions(
            window_days=options['window_days'],
            force=options['force'],
        )
        self.stdout.write(self.style.SUCCESS(str(result)))
