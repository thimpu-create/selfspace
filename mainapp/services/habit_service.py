# services/habit_service.py

from django.utils import timezone
from mainapp.models import Habit, HabitLog
from datetime import timedelta
from collections import defaultdict

def create_habit(user, name):
    return Habit.objects.create(user=user, name=name)


def get_user_habits(user):
    return Habit.objects.filter(user=user)


def log_habit(user, habit_id, date=None):
    if date is None:
        date = timezone.localdate()

    habit = Habit.objects.get(id=habit_id, user=user)

    log, created = HabitLog.objects.get_or_create(
        habit=habit,
        date=date,
    )

    # 🔥 toggle behavior
    if not created:
        log.delete()
        return None

    return log


def is_habit_done_today(habit):
    today = timezone.localdate()
    return HabitLog.objects.filter(habit=habit, date=today).exists()


def get_habits_with_status(user):
    habits = Habit.objects.filter(user=user)
    today = timezone.localdate()
    yesterday = today - timedelta(days=1)

    # ✅ Fetch all logs once
    logs_today = set(
        HabitLog.objects.filter(
            habit__user=user,
            date=today
        ).values_list("habit_id", flat=True)
    )

    logs_yesterday = set(
        HabitLog.objects.filter(
            habit__user=user,
            date=yesterday
        ).values_list("habit_id", flat=True)
    )

    data = []

    for habit in habits:
        done = habit.id in logs_today
        missed_yesterday = habit.id not in logs_yesterday

        data.append({
            "habit": habit,
            "done": done,
            "missed_yesterday": missed_yesterday,
            "streak": calculate_streak(habit),
            "longest": calculate_longest_streak(habit),
        })

    return data


def calculate_streak(habit):
    today = timezone.localdate()
    streak = 0
    current_day = today

    while True:
        exists = HabitLog.objects.filter(
            habit=habit,
            date=current_day,
            completed=True
        ).exists()

        if exists:
            streak += 1
            current_day -= timedelta(days=1)
        else:
            break

    return streak

def calculate_longest_streak(habit):
    logs = habit.logs.filter(completed=True).order_by("date")

    longest = 0
    current = 0
    prev_date = None

    for log in logs:
        if prev_date and (log.date - prev_date).days == 1:
            current += 1
        else:
            current = 1

        longest = max(longest, current)
        prev_date = log.date

    return longest

def get_habit_analytics(user):
    habits = Habit.objects.filter(user=user)

    analytics = []

    today = timezone.localdate()
    last_7_days = today - timedelta(days=6)  # include today → 7 days total

    for habit in habits:
        logs = habit.logs.filter(completed=True)

        total_days = logs.count()

        # weekly count
        weekly_count = logs.filter(date__gte=last_7_days).count()

        # ✅ percentage (this is what your UI needs)
        weekly_percentage = (weekly_count / 7) * 100

        # streaks
        current_streak = calculate_streak(habit)
        longest_streak = calculate_longest_streak(habit)

        # ✅ missed days (useful for insights later)
        missed_days = 7 - weekly_count

        days_since_start = (today - habit.created_at.date()).days + 1

        if days_since_start > 0:
            consistency = (total_days / days_since_start) * 100
        else:
            consistency = 0
        
        last_log = logs.order_by("-date").first()
        heatmap = get_habit_heatmap(habit)

        analytics.append({
            "habit": habit,
            "total": total_days,
            "weekly": weekly_count,
            "weekly_percentage": round(weekly_percentage, 1),
            "missed_days": missed_days,
            "streak": current_streak,
            "consistency": round(consistency, 1),
            "longest": longest_streak,
            "last_completed": last_log.date if last_log else None,
            "heatmap": heatmap,
        })

    return analytics


def get_habit_heatmap(habit, days=60):
    today = timezone.localdate()
    start_date = today - timedelta(days=days - 1)

    # ✅ get all completed days
    logs = set(
        habit.logs.filter(date__gte=start_date)
        .values_list("date", flat=True)
    )

    heatmap = []

    current = start_date
    while current <= today:
        heatmap.append({
            "date": current,
            "completed": current in logs
        })
        current += timedelta(days=1)

    return heatmap