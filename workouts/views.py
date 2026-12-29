from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Q

from .models import Exercise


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