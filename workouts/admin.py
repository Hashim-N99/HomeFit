from django.contrib import admin

from .models import (
    Category,
    Exercise,
    WorkoutPlan,
    WorkoutDay,
    WorkoutExercise,
    WorkoutSession,
    ExerciseLog
)


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):

    list_display = ('id', 'name')
    search_fields = ('name',)


@admin.register(Exercise)
class ExerciseAdmin(admin.ModelAdmin):

    list_display = (
        'name',
        'category',
        'muscle_group',
        'difficulty',
        'equipment'
    )

    search_fields = (
        'name',
        'muscle_group'
    )

    list_filter = (
        'category',
        'difficulty',
        'equipment'
    )


class WorkoutExerciseInline(admin.TabularInline):

    model = WorkoutExercise
    extra = 1


@admin.register(WorkoutDay)
class WorkoutDayAdmin(admin.ModelAdmin):

    list_display = (
        'workout_plan',
        'day_number',
        'title',
        'is_rest_day'
    )

    inlines = [WorkoutExerciseInline]


@admin.register(WorkoutPlan)
class WorkoutPlanAdmin(admin.ModelAdmin):

    list_display = (
        'name',
        'difficulty',
        'duration_weeks',
        'is_public'
    )

    list_filter = (
        'difficulty',
        'is_public'
    )

    search_fields = ('name',)


@admin.register(WorkoutSession)
class WorkoutSessionAdmin(admin.ModelAdmin):

    list_display = (
        'user',
        'started_at',
        'duration_minutes',
        'status'
    )

    list_filter = ('status',)


admin.site.register(WorkoutExercise)
admin.site.register(ExerciseLog)