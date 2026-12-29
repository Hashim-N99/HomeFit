from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required

from accounts.models import UserProfile
from workouts.models import WorkoutSession


# Home Page

def home_view(request):

    return render(
        request,
        'core/home.html'
    )


# User Dashboard

@login_required
def dashboard_view(request):

    profile, created = UserProfile.objects.get_or_create(
        user=request.user
    )

    if not profile.height or not profile.weight:
        return redirect('profile_setup')

    completed_workouts = WorkoutSession.objects.filter(
        user=request.user,
        status='completed'
    ).count()

    context = {
        'profile': profile,
        'completed_workouts': completed_workouts
    }

    return render(
        request,
        'core/dashboard.html',
        context
    )