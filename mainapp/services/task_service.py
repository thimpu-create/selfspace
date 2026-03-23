from django.utils import timezone
from mainapp.models import Task
from datetime import timedelta


def create_task(user, title, due_date=None, description="", goal=None):
    task = Task.objects.create(
        user=user,
        title=title,
        description=description,
        due_date=due_date,
        goal=goal
    )
    return task

def get_today_tasks(user):
    today = timezone.localdate()
    return Task.objects.filter(user=user, due_date__date=today)

def get_tomorrow_tasks(user):
    tomorrow = timezone.localdate() + timedelta(days=1)

    return Task.objects.filter(
        user=user,
        due_date__date=tomorrow
    ).order_by("due_date")

def get_pending_tasks(user):
    return Task.objects.filter(user=user, status="todo")


def complete_task(task):
    task.status = "done"
    task.save()
    return task


def reschedule_task(task, new_date):
    task.due_date = new_date
    task.save()
    return task