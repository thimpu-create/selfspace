from django.db import models
from django.contrib.auth import get_user_model
User = get_user_model()

class Task(models.Model):
    STATUS_CHOICES = [
        ("todo", "To Do"),
        ("done", "Done"),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE)
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)

    due_date = models.DateTimeField(null=True, blank=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default="todo")

    goal = models.ForeignKey(
        "Goal",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="tasks"
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title
    

class Habit(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    name = models.CharField(max_length=255)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name
    

class HabitLog(models.Model):
    habit = models.ForeignKey(Habit, on_delete=models.CASCADE, related_name="logs")
    date = models.DateField()
    completed = models.BooleanField(default=True)

    class Meta:
        unique_together = ("habit", "date")

    def __str__(self):
        return f"{self.habit.name} - {self.date}"
    
class JournalEntry(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    content = models.TextField()

    date = models.DateField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("user", "date")

    def __str__(self):
        return f"Journal - {self.date}"
    
class Goal(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title
    
class DailySummary(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    date = models.DateField()

    notes = models.TextField(blank=True)

    class Meta:
        unique_together = ("user", "date")


class WeeklyReview(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)

    week_start = models.DateField()  # Monday (or your chosen start)

    # Snapshot
    tasks_completed = models.IntegerField(default=0)
    tasks_total = models.IntegerField(default=0)
    habit_completion_rate = models.FloatField(default=0)

    # Reflection
    went_well = models.TextField(blank=True)
    didnt_go_well = models.TextField(blank=True)
    improve_next = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("user", "week_start")