from datetime import timedelta
from django.utils import timezone

def get_week_range(date):
    start = date - timedelta(days=date.weekday())  # Monday
    end = start + timedelta(days=6)
    return start, end


from mainapp.models import Task, HabitLog

def generate_weekly_stats(user, week_start):
    week_end = week_start + timedelta(days=6)

    # Tasks
    tasks = Task.objects.filter(
        user=user,
        due_date__date__range=(week_start, week_end)
    )

    tasks_total = tasks.count()
    tasks_completed = tasks.filter(status="done").count()

    # ✅ NEW — missed tasks (limit 5)
    today = timezone.localdate()

    missed_tasks = tasks.filter(
        status="todo",
        due_date__date__lt=today
    ).order_by("due_date")[:5]

    # Habits
    habit_logs = HabitLog.objects.filter(
        habit__user=user,
        date__range=(week_start, week_end),
        completed=True
    )

    total_possible = HabitLog.objects.filter(
        habit__user=user,
        date__range=(week_start, week_end)
    ).count()

    habit_completion_rate = (
        (habit_logs.count() / total_possible) * 100
        if total_possible > 0 else 0
    )

    return {
        "tasks_total": tasks_total,
        "tasks_completed": tasks_completed,
        "habit_completion_rate": round(habit_completion_rate, 1),

        # ✅ NEW
        "missed_tasks": missed_tasks,
    }


from mainapp.models import WeeklyReview

def get_or_create_review(user, week_start):
    stats = generate_weekly_stats(user, week_start)

    review, _ = WeeklyReview.objects.update_or_create(
        user=user,
        week_start=week_start,
        defaults=stats
    )

    return review


def generate_weekly_insights(review):
    insights = []

    # Tasks
    if review.tasks_total > 0:
        completion_rate = review.tasks_completed / review.tasks_total

        if completion_rate < 0.5:
            insights.append("⚠️ You completed less than half your tasks")
        elif completion_rate > 0.8:
            insights.append("🔥 Strong task completion this week")

    # Habits
    if review.habit_completion_rate < 50:
        insights.append("⚠️ Habit consistency was low")
    elif review.habit_completion_rate > 80:
        insights.append("🔥 Excellent habit consistency")

    return insights


def get_previous_week_review(user, current_week_start):
    previous_week_start = current_week_start - timedelta(days=7)
    return WeeklyReview.objects.filter(user=user, week_start=previous_week_start).first()