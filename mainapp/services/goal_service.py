# services/goal_service.py

from mainapp.models import Goal, Task

def create_goal(user, title, description=""):
    return Goal.objects.create(
        user=user,
        title=title,
        description=description
    )


def get_user_goals(user):
    return Goal.objects.filter(user=user)


def get_goal_progress(goal):
    total_tasks = goal.tasks.count()
    if total_tasks == 0:
        return 0

    completed = goal.tasks.filter(status="done").count()
    return int((completed / total_tasks) * 100)