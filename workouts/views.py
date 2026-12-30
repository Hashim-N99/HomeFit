from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.contrib import messages
from django.db import transaction
from django.db.models import Q, Count
from django.views.decorators.http import require_POST

from .models import (
    Exercise, 
    WorkoutPlan, 
    WorkoutDay, 
    WorkoutExercise
)

from .forms import (
    WorkoutPlanForm,
    WorkoutDayForm,
    WorkoutExerciseFormSet,
)


# Retrieve available exercises

def available_exercises():

    exercises = Exercise.objects.select_related('category')

    field_names = [
        field.name for field in Exercise._meta.fields
    ]

    if 'is_active' in field_names:
        exercises = exercises.filter(is_active=True)

    return exercises


# Exercise Library

@login_required
def exercise_list_view(request):

    exercises = available_exercises()

    # Get filter options from available exercises

    muscle_groups = set()

    for exercise in exercises:
        for muscle_name in exercise.muscle_group.split(','):
            muscle_name = muscle_name.strip().title()

            if muscle_name:
                muscle_groups.add(muscle_name)

    muscle_groups = sorted(muscle_groups)

    equipment_options = exercises.exclude(
        equipment=''
    ).order_by('equipment').values_list(
        'equipment',
        flat=True
    ).distinct()

    equipment_labels = dict(
        Exercise._meta.get_field('equipment').flatchoices
    )

    equipment_choices = [
        (value, equipment_labels.get(value, value))
        for value in equipment_options
    ]

    difficulty_choices = Exercise._meta.get_field(
        'difficulty'
    ).choices

    # Retrieve user search and filters

    search = request.GET.get('search', '').strip()

    muscle = request.GET.get('muscle', '')

    difficulty = request.GET.get('difficulty', '')

    equipment = request.GET.get('equipment', '')

    # Search exercises

    if search:

        exercises = exercises.filter(
            Q(name__icontains=search) |
            Q(description__icontains=search) |
            Q(muscle_group__icontains=search) |
            Q(category__name__icontains=search)
        )

    # Apply filters

    if muscle:

        exercises = exercises.filter(
            muscle_group__icontains=muscle
        )

    if difficulty:

        exercises = exercises.filter(
            difficulty=difficulty
        )

    if equipment:

        exercises = exercises.filter(
            equipment=equipment
        )

    # Sort exercises

    exercises = exercises.order_by('name', 'pk')

    # Pagination

    paginator = Paginator(exercises, 9)

    page_number = request.GET.get('page')

    page_obj = paginator.get_page(page_number)

    # Preserve search and filters during pagination

    query_params = request.GET.copy()

    query_params.pop('page', None)

    context = {
        'page_obj': page_obj,
        'total_exercises': paginator.count,
        'muscle_groups': muscle_groups,
        'difficulty_choices': difficulty_choices,
        'equipment_choices': equipment_choices,
        'search': search,
        'selected_muscle': muscle,
        'selected_difficulty': difficulty,
        'selected_equipment': equipment,
        'query_string': query_params.urlencode(),
    }

    return render(
        request,
        'workouts/exercise_list.html',
        context
    )


# Individual Exercise Details

@login_required
def exercise_detail_view(request, pk):

    exercises = available_exercises()

    exercise = get_object_or_404(
        exercises,
        pk=pk
    )

    # Find exercises in the same category

    related_exercises = exercises.filter(
        category=exercise.category
    ).exclude(
        pk=exercise.pk
    ).order_by('name', 'pk')[:3]

    # Convert instruction lines into a list

    instructions = [
        line.strip()
        for line in exercise.instructions.splitlines()
        if line.strip()
    ]

    context = {
        'exercise': exercise,
        'instructions': instructions,
        'related_exercises': related_exercises,
    }

    return render(
        request,
        'workouts/exercise_detail.html',
        context
    )

# =====================================
# PHASE 6 - WORKOUT MANAGEMENT
# =====================================

WEEKDAYS = {
    1: 'Monday',
    2: 'Tuesday',
    3: 'Wednesday',
    4: 'Thursday',
    5: 'Friday',
    6: 'Saturday',
    7: 'Sunday',
}


def accessible_workout_plans(user):

    return WorkoutPlan.objects.filter(
        Q(created_by=user) | Q(is_public=True)
    )


def owned_workout_plan(user, pk):

    return get_object_or_404(
        WorkoutPlan,
        pk=pk,
        created_by=user
    )


def owned_workout_day(user, pk):

    return get_object_or_404(
        WorkoutDay.objects.select_related('workout_plan'),
        pk=pk,
        workout_plan__created_by=user
    )

# =====================================
# 1. WORKOUT LIST
# =====================================

@login_required
def workout_list_view(request):

    search = request.GET.get('search', '').strip()
    difficulty = request.GET.get('difficulty', '')

    my_workouts = WorkoutPlan.objects.filter(
        created_by=request.user
    )

    public_workouts = WorkoutPlan.objects.filter(
        is_public=True
    ).exclude(
        created_by=request.user
    )

    # Search functionality
    if search:

        my_workouts = my_workouts.filter(
            Q(name__icontains=search) |
            Q(description__icontains=search)
        )

        public_workouts = public_workouts.filter(
            Q(name__icontains=search) |
            Q(description__icontains=search)
        )

    # Difficulty filter
    if difficulty in dict(WorkoutPlan.LEVEL_CHOICES):

        my_workouts = my_workouts.filter(
            difficulty=difficulty
        )

        public_workouts = public_workouts.filter(
            difficulty=difficulty
        )

    # Count workout days and exercises
    my_workouts = my_workouts.annotate(

        total_days=Count(
            'days',
            distinct=True
        ),

        total_exercises=Count(
            'days__workout_exercises',
            distinct=True
        )

    ).order_by('-created_at')

    public_workouts = public_workouts.annotate(

        total_days=Count(
            'days',
            distinct=True
        ),

        total_exercises=Count(
            'days__workout_exercises',
            distinct=True
        )

    ).order_by('-created_at')

    context = {

        'my_workouts': my_workouts,
        'public_workouts': public_workouts,

        'total_my_workouts': WorkoutPlan.objects.filter(
            created_by=request.user
        ).count(),

        'total_public_workouts': WorkoutPlan.objects.filter(
            is_public=True
        ).exclude(
            created_by=request.user
        ).count(),

        'difficulty_choices': WorkoutPlan.LEVEL_CHOICES,
        'selected_difficulty': difficulty,
        'search': search,
    }

    return render(
        request,
        'workouts/workout_list.html',
        context
    )

# =====================================
# 2. CREATE WORKOUT PLAN
# =====================================

@login_required
def workout_create_view(request):

    if request.method == 'POST':

        form = WorkoutPlanForm(
            request.POST,
            request.FILES
        )

        if form.is_valid():

            with transaction.atomic():

                workout = form.save(commit=False)

                workout.created_by = request.user

                workout.save()

                # Automatically create seven days
                WorkoutDay.objects.bulk_create([

                    WorkoutDay(
                        workout_plan=workout,
                        day_number=day_number,
                        title='Rest Day',
                        is_rest_day=True
                    )

                    for day_number in range(1, 8)

                ])

            messages.success(
                request,
                'Workout plan created successfully!'
            )

            return redirect(
                'workout_detail',
                pk=workout.pk
            )

    else:

        form = WorkoutPlanForm()

    context = {

        'form': form,
        'page_title': 'Create Workout Plan',
        'button_text': 'Create Workout',
        'is_edit': False,
    }

    return render(
        request,
        'workouts/workout_form.html',
        context
    )

# =====================================
# 3. WORKOUT DETAILS
# =====================================

@login_required
def workout_detail_view(request, pk):

    workout = get_object_or_404(
        accessible_workout_plans(request.user),
        pk=pk
    )

    workout_days = list(

        workout.days.prefetch_related(
            'workout_exercises__exercise'
        ).all()

    )

    total_exercises = 0
    training_days = 0
    rest_days = 0

    for day in workout_days:

        day.weekday_name = WEEKDAYS.get(
            day.day_number,
            'Unknown Day'
        )

        day.exercises = list(
            day.workout_exercises.all()
        )

        day.exercise_count = len(day.exercises)

        total_exercises += day.exercise_count

        if day.is_rest_day:

            rest_days += 1

        else:

            training_days += 1

    context = {

        'workout': workout,
        'workout_days': workout_days,

        'is_owner': (
            workout.created_by_id == request.user.pk
        ),

        'total_exercises': total_exercises,
        'training_days': training_days,
        'rest_days': rest_days,
    }

    return render(
        request,
        'workouts/workout_detail.html',
        context
    )

# =====================================
# 4. EDIT WORKOUT PLAN
# =====================================

@login_required
def workout_edit_view(request, pk):

    workout = owned_workout_plan(
        request.user,
        pk
    )

    if request.method == 'POST':

        form = WorkoutPlanForm(
            request.POST,
            request.FILES,
            instance=workout
        )

        if form.is_valid():

            form.save()

            messages.success(
                request,
                'Workout plan updated successfully!'
            )

            return redirect(
                'workout_detail',
                pk=workout.pk
            )

    else:

        form = WorkoutPlanForm(
            instance=workout
        )

    context = {

        'form': form,
        'workout': workout,
        'page_title': 'Edit Workout Plan',
        'button_text': 'Save Changes',
        'is_edit': True,
    }

    return render(
        request,
        'workouts/workout_form.html',
        context
    )

# =====================================
# 5. DELETE WORKOUT PLAN
# =====================================

@login_required
def workout_delete_view(request, pk):

    workout = owned_workout_plan(
        request.user,
        pk
    )

    if request.method == 'POST':

        workout_name = workout.name

        workout.delete()

        messages.success(
            request,
            f'"{workout_name}" was deleted successfully.'
        )

        return redirect('workout_list')

    context = {

        'workout': workout,
    }

    return render(
        request,
        'workouts/workout_confirm_delete.html',
        context
    )

# =====================================
# 6. EDIT WORKOUT DAY
# =====================================

@login_required
def workout_day_edit_view(request, pk):

    day = owned_workout_day(
        request.user,
        pk
    )

    workout = day.workout_plan

    if request.method == 'POST':

        form = WorkoutDayForm(
            request.POST,
            instance=day
        )

        if form.is_valid():

            is_rest_day = form.cleaned_data[
                'is_rest_day'
            ]

            if (
                is_rest_day
                and day.workout_exercises.exists()
            ):

                form.add_error(

                    'is_rest_day',

                    'Remove all exercises before '
                    'changing this to a rest day.'
                )

            else:

                form.save()

                messages.success(
                    request,
                    'Workout day updated successfully!'
                )

                return redirect(
                    'workout_detail',
                    pk=workout.pk
                )

    else:

        form = WorkoutDayForm(
            instance=day
        )

    context = {

        'form': form,
        'day': day,
        'workout': workout,

        'weekday_name': WEEKDAYS.get(
            day.day_number
        ),
    }

    return render(
        request,
        'workouts/workout_day_form.html',
        context
    )

# =====================================
# 7. MANAGE WORKOUT EXERCISES
# =====================================

@login_required
def workout_exercises_view(request, pk):

    day = owned_workout_day(
        request.user,
        pk
    )

    workout = day.workout_plan

    if day.is_rest_day:

        messages.warning(

            request,

            'Change this to a training day '
            'before adding exercises.'
        )

        return redirect(
            'workout_day_edit',
            pk=day.pk
        )

    if request.method == 'POST':

        formset = WorkoutExerciseFormSet(

            request.POST,

            instance=day,

            prefix='exercises'
        )

        if formset.is_valid():

            with transaction.atomic():

                formset.save()

            messages.success(

                request,

                'Workout exercises saved successfully!'
            )

            return redirect(
                'workout_detail',
                pk=workout.pk
            )

    else:

        formset = WorkoutExerciseFormSet(

            instance=day,

            prefix='exercises'
        )

    context = {

        'formset': formset,
        'day': day,
        'workout': workout,

        'weekday_name': WEEKDAYS.get(
            day.day_number
        ),
    }

    return render(

        request,

        'workouts/workout_exercises_form.html',

        context
    )

# =====================================
# 8. COPY PUBLIC WORKOUT PLAN
# =====================================

@login_required
@require_POST
def workout_copy_view(request, pk):

    original = get_object_or_404(

        WorkoutPlan,

        pk=pk,

        is_public=True
    )

    with transaction.atomic():

        # Create a new private workout plan
        new_workout = WorkoutPlan.objects.create(

            name=f'{original.name[:143]} (Copy)',

            description=original.description,

            difficulty=original.difficulty,

            duration_weeks=original.duration_weeks,

            created_by=request.user,

            is_public=False,
        )

        original_days = {

            day.day_number: day

            for day in original.days.prefetch_related(
                'workout_exercises'
            )
        }

        # Copy the weekly schedule
        for day_number in range(1, 8):

            old_day = original_days.get(day_number)

            new_day = WorkoutDay.objects.create(

                workout_plan=new_workout,

                day_number=day_number,

                title=(
                    old_day.title
                    if old_day
                    else 'Rest Day'
                ),

                is_rest_day=(
                    old_day.is_rest_day
                    if old_day
                    else True
                ),
            )

            if old_day and not old_day.is_rest_day:

                WorkoutExercise.objects.bulk_create([

                    WorkoutExercise(

                        workout_day=new_day,

                        exercise_id=item.exercise_id,

                        sets=item.sets,

                        reps=item.reps,

                        duration_seconds=item.duration_seconds,

                        rest_seconds=item.rest_seconds,

                        order=item.order,
                    )

                    for item in old_day.workout_exercises.all()

                ])

    messages.success(

        request,

        'Workout plan copied to My Workouts!'
    )

    return redirect(

        'workout_detail',

        pk=new_workout.pk
    )
