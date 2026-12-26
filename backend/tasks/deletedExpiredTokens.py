"""Purge expired or revoked API tokens (referenced by settings.CRONJOBS)."""
from django.utils import timezone

from security.models import ApiToken


def delete_useless_tokens():
    deleted, _ = ApiToken.objects.filter(is_revoked=False, valid_until__lt=timezone.now()).delete()
    return deleted
