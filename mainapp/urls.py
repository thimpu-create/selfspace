from django.urls import path
from . import views

app_name = 'mainapp'

urlpatterns = [
    # Dashboard
    path('', views.home, name='home'),
    path('day/<str:date>/', views.day_view, name='day_view'),

    # Auth
    path('login/', views.login_page, name='login'),
    path('login_user/', views.login_user, name='login_user'),
    path('logout/', views.logout_user, name='logout'),
    path('register/', views.register_page, name='register'),
    path('register_user/', views.register_user, name='register_user'),

    # Tasks
    path('task/create/', views.create_task_view, name='create_task'),
    path('task/<int:task_id>/complete/', views.complete_task_view, name='complete_task'),

    # Habits
    path('habit/<int:habit_id>/log/', views.log_habit_view, name='log_habit'),
    path('habit/create/', views.create_habit_view, name='create_habit'),
    path('habits/analytics/', views.habit_analytics_view, name='habit_analytics'),

    # Journal
    path('journal/create/', views.create_journal_view, name='create_journal'),

    # Weekly Review
    path('review/weekly/', views.weekly_review_view, name='weekly_review'),
]