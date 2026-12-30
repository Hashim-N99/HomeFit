from django.urls import path
from . import views


urlpatterns = [

    # =====================================
    # PHASE 5 - EXERCISE LIBRARY
    # =====================================

    path(
        'exercises/',
        views.exercise_list_view,
        name='exercise_list'
    ),

    path(
        'exercises/<int:pk>/',
        views.exercise_detail_view,
        name='exercise_detail'
    ),


    # =====================================
    # PHASE 6 - WORKOUT MANAGEMENT
    # =====================================

    # Workout list
    path(
        'plans/',
        views.workout_list_view,
        name='workout_list'
    ),

    # Create workout
    path(
        'plans/create/',
        views.workout_create_view,
        name='workout_create'
    ),

    # Workout details
    path(
        'plans/<int:pk>/',
        views.workout_detail_view,
        name='workout_detail'
    ),

    # Edit workout
    path(
        'plans/<int:pk>/edit/',
        views.workout_edit_view,
        name='workout_edit'
    ),

    # Delete workout
    path(
        'plans/<int:pk>/delete/',
        views.workout_delete_view,
        name='workout_delete'
    ),

    # Copy public workout
    path(
        'plans/<int:pk>/copy/',
        views.workout_copy_view,
        name='workout_copy'
    ),

    # Configure workout day
    path(
        'days/<int:pk>/edit/',
        views.workout_day_edit_view,
        name='workout_day_edit'
    ),

    # Manage exercises
    path(
        'days/<int:pk>/exercises/',
        views.workout_exercises_view,
        name='workout_exercises'
    ),

]