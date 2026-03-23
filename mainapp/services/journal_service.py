# services/journal_service.py

from django.utils import timezone
from mainapp.models import JournalEntry

def create_entry(user, content, date=None):
    if date is None:
        date = timezone.localdate()

    entry, _ = JournalEntry.objects.update_or_create(
        user=user,
        date=date,
        defaults={"content": content}
    )

    return entry


def get_entries_by_date(user, date):
    return JournalEntry.objects.filter(user=user, date=date)


def get_recent_entries(user, limit=7):
    return JournalEntry.objects.filter(user=user).order_by("-date")[:limit]