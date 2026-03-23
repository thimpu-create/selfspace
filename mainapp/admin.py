from django.contrib import admin

# Register your models here.
from .models import *


admin.site.register(Task)
admin.site.register(Habit)
admin.site.register(HabitLog)
admin.site.register(JournalEntry)
admin.site.register(WeeklyReview)
admin.site.register(Goal)
admin.site.register(DailySummary)
admin.site.site_header = "Selfspace Dashboard Admin"
admin.site.index_title = "Manage Your Data"
admin.site.site_title = "Selfspace Dashboard Admin Portal"
