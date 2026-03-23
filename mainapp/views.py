from django.shortcuts import render, redirect, reverse
from django.contrib.auth import get_user_model, authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
import calendar
from datetime import date
from .models import Task, Habit, JournalEntry
from datetime import datetime
from django.utils import timezone
from datetime import timedelta


from .services.dashboard_service import get_dashboard_data, get_day_data
from .services.task_service import create_task, complete_task, get_tomorrow_tasks
from .services.habit_service import log_habit, create_habit
from .services.journal_service import create_entry, get_entries_by_date, get_recent_entries
from .services.weekly_review_service import  get_or_create_review, generate_weekly_insights, get_week_range, generate_weekly_stats, get_previous_week_review

User = get_user_model()


@login_required
def home(request):
    today = timezone.localdate()

    # ✅ Get month/year from query params
    year = int(request.GET.get("year", today.year))
    month = int(request.GET.get("month", today.month))

    cal = calendar.Calendar()
    month_days = []

    for d in cal.itermonthdates(year, month):
        has_task = Task.objects.filter(
            user=request.user,
            due_date__date=d
        ).exists()

        month_days.append({
            "date": d,
            "day": d.day,
            "has_task": has_task,
            "current_month": d.month == month,  # 👈 important
        })

    # ✅ Navigation logic
    if month == 1:
        prev_month = 12
        prev_year = year - 1
    else:
        prev_month = month - 1
        prev_year = year

    if month == 12:
        next_month = 1
        next_year = year + 1
    else:
        next_month = month + 1
        next_year = year

    data = get_dashboard_data(request.user)
    tomorrow_tasks = get_tomorrow_tasks(request.user)
    today_journal = get_entries_by_date(request.user, today).first()
    recent_entries = get_recent_entries(request.user)

    return render(request, "home.html", {
        "tasks": data["tasks"],
        "habits": data["habits"],
        "calendar_days": month_days,
        "today": today,
        "tomorrow_tasks": tomorrow_tasks,
        "today_journal": today_journal,
        "recent_entries": recent_entries,

        # ✅ new
        "month": month,
        "year": year,
        "prev_month": prev_month,
        "prev_year": prev_year,
        "next_month": next_month,
        "next_year": next_year,
    })



def login_page(request):
    return render(request, 'login.html')

def login_user(request):
    # Check if there's a 'next' parameter in the request
    next_url = request.GET.get('next') or request.POST.get('next')
    
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            login(request, user)
            print('Login successful')

            if next_url:
                return redirect(next_url)
            return redirect('mainapp:home')
        
        # If authentication fails
        messages.warning(request, 'Invalid username or password')
        # Keep the next parameter in the redirect
        if next_url:
            return redirect(f"{reverse('mainapp:login')}?next={next_url}")
        return redirect('mainapp:login')


def logout_user(request):
    logout(request)
    return redirect('mainapp:login')

def register_page(request):
    return render(request, 'register.html')

def register_user(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')

        if User.objects.filter(username=username).exists():
            messages.warning(request, 'Username already exists')
            return redirect('mainapp:register')

        User.objects.create_user(
            username=username,
            email=email,
            password=password
        )

    return redirect('mainapp:login')



@login_required
def create_task_view(request):
    if request.method == "POST":
        title = request.POST.get("title")
        description = request.POST.get("description", "")
        due_date = request.POST.get("due_date")

        create_task(
            user=request.user,
            title=title,
            description=description,
            due_date=due_date if due_date else None
        )

    return redirect('mainapp:home')

@login_required
def complete_task_view(request, task_id):
    from .models import Task

    task = Task.objects.get(id=task_id, user=request.user)

    complete_task(task)

    return redirect('mainapp:home')


@login_required
def log_habit_view(request, habit_id):
    date_str = request.GET.get("date")

    if date_str:
        try:
            log_date = datetime.strptime(date_str, "%Y-%m-%d").date()
        except ValueError:
            log_date = timezone.localdate()
    else:
        log_date = timezone.localdate()

    log_habit(request.user, habit_id, log_date)

    return redirect(request.META.get('HTTP_REFERER', 'mainapp:home'))


@login_required
def create_journal_view(request):
    if request.method == "POST":
        content = request.POST.get("content")
        date_str = request.POST.get("date")

        if date_str:
            try:
                entry_date = datetime.strptime(date_str, "%Y-%m-%d").date()
            except ValueError:
                entry_date = timezone.localdate()
        else:
            entry_date = timezone.localdate()

        if content:
            create_entry(request.user, content, entry_date)

    return redirect(request.META.get('HTTP_REFERER', 'mainapp:home'))

@login_required
def create_habit_view(request):
    if request.method == "POST":
        name = request.POST.get("name")

        if name:
            create_habit(request.user, name)

    return redirect("mainapp:home")


@login_required
def habit_analytics_view(request):
    from .services.habit_service import get_habit_analytics

    data = get_habit_analytics(request.user)

    return render(request, "habit_analytics.html", {
        "analytics": data
    })


@login_required
def day_view(request, date):
    data = get_day_data(request.user, date)

    return render(request, "day_view.html", {
        "date": data["date"],
        "tasks": data["tasks"],
        "habits": data["habits"],
        "journal": data["journal"],
    })


@login_required
def weekly_review_view(request):
    today = timezone.localdate()
    week_start, week_end = get_week_range(today)

    review = get_or_create_review(request.user, week_start)
    insights = generate_weekly_insights(review)

    # ✅ NEW — get stats again for missed tasks
    stats = generate_weekly_stats(request.user, week_start)
    previous_week_review = get_previous_week_review(request.user, week_start)  # for potential future use

    if request.method == "POST":
        review.went_well = request.POST.get("went_well")
        review.didnt_go_well = request.POST.get("didnt_go_well")
        review.improve_next = request.POST.get("improve_next")
        review.save()
        return redirect("mainapp:home")

    return render(request, "weekly_review.html", {
        "review": review,
        "week_start": week_start,
        "week_end": week_end,
        "insights": insights,
        "previous_review" : previous_week_review,

        # ✅ NEW
        "missed_tasks": stats["missed_tasks"],
    })