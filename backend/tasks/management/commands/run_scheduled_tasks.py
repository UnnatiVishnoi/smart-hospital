"""Run all GIMAO/SmartHospital periodic maintenance jobs in one process (Render Cron)."""
from django.core.management.base import BaseCommand

from tasks.deletedExpiredTokens import delete_useless_tokens
from tasks.updateBtStatus import update_bt_status
from tasks.updateCalendarDates import update_calendar_counters
from tasks.counterCron import update_counter
from smart_hospital.services.prediction import run_predictions


class Command(BaseCommand):
    help = 'Run scheduled work-order status, counter, token cleanup and prediction jobs.'

    def handle(self, *args, **options):
        update_bt_status()
        self.stdout.write('update_bt_status: done')
        update_calendar_counters()
        self.stdout.write('update_calendar_counters: done')
        update_counter()
        self.stdout.write('update_counter: done')
        deleted = delete_useless_tokens()
        self.stdout.write(f'delete_useless_tokens: {deleted}')
        predictions = run_predictions(force=True)
        self.stdout.write(f'run_predictions: {predictions}')
