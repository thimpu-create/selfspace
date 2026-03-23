# services/dashboard_service.py

from django.utils import timezone
from .task_service import get_today_tasks
from mainapp.models import JournalEntry
from .habit_service import get_habits_with_status
from .journal_service import get_recent_entries
from mainapp.models import Task, Habit, HabitLog, JournalEntry

from datetime import datetime

def get_dashboard_data(user):
    today = timezone.localdate()

    tasks = get_today_tasks(user)
    habits = get_habits_with_status(user)

    # ✅ Journal (today)
    today_journal = JournalEntry.objects.filter(
        user=user,
        date=today
    ).first()

    # ✅ Recent entries
    recent_entries = get_recent_entries(user, limit=5)

    return {
        "date": today,
        "tasks": tasks,
        "habits": habits,

        # ✅ new
        "today_journal": today_journal,
        "recent_entries": recent_entries,
    }

def get_day_data(user, date_str):
    try:
        date = datetime.strptime(date_str, "%Y-%m-%d").date()
    except ValueError:
        return {
            "date": None,
            "tasks": [],
            "habits": [],
            "journal": None,
        }

    # ✅ Tasks for that day
    tasks = Task.objects.filter(
        user=user,
        due_date__date=date
    )

    # ✅ Habits with status for that day
    habits = Habit.objects.filter(user=user)

    habit_data = []
    for habit in habits:
        log = HabitLog.objects.filter(
            habit=habit,
            date=date
        ).first()

        habit_data.append({
            "habit": habit,
            "done": log.completed if log else False,
        })

    # ✅ Journal for that day
    journal = JournalEntry.objects.filter(
        user=user,
        date=date
    ).first()

    return {
        "date": date,
        "tasks": tasks,
        "habits": habit_data,
        "journal": journal,
    }