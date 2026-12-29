from datetime import timedelta

from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.utils import timezone

from accounts.models import UserProfile
from workouts.models import WorkoutSession


# Homepage

def home_view(request):

    return render(request, 'core/home.html')


# Dashboard

@login_required
def dashboard_view(request):

    profile, created = UserProfile.objects.get_or_create(
        user=request.user
    )

    if not profile.height or not profile.weight:

        return redirect('profile_setup')

    # All completed workouts of the current user

    completed_sessions = WorkoutSession.objects.filter(
        user=request.user,
        status='completed'
    )

    completed_workouts = completed_sessions.count()

    # Today's date

    today = timezone.localdate()

    # Find Monday of the current week

    week_start = today - timedelta(
        days=today.weekday()
    )

    week_end = week_start + timedelta(days=7)

    # Workouts completed this week

    weekly_workouts = completed_sessions.filter(
        completed_at__date__gte=week_start,
        completed_at__date__lt=week_end
    ).count()

    # Recent workout history

    recent_workouts = completed_sessions.order_by(
        '-completed_at',
        '-started_at'
    )[:5]

    # Target weight difference

    weight_difference = None

    if profile.target_weight:

        weight_difference = round(
            abs(profile.target_weight - profile.weight),
            1
        )

    context = {
        'profile': profile,
        'completed_workouts': completed_workouts,
        'weekly_workouts': weekly_workouts,
        'recent_workouts': recent_workouts,
        'weight_difference': weight_difference,
    }

    return render(
        request,
        'core/dashboard.html',
        context
    )