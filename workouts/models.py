from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator


# 1. Exercise Category

class Category(models.Model):

    name = models.CharField(
        max_length=100,
        unique=True
    )

    description = models.TextField(blank=True)

    image = models.ImageField(
        upload_to='categories/',
        blank=True,
        null=True
    )

    class Meta:
        verbose_name_plural = 'Categories'

    def __str__(self):
        return self.name


# 2. Exercise

class Exercise(models.Model):

    DIFFICULTY_CHOICES = [
        ('beginner', 'Beginner'),
        ('intermediate', 'Intermediate'),
        ('advanced', 'Advanced'),
    ]

    EQUIPMENT_CHOICES = [
        ('none', 'No Equipment'),
        ('dumbbell', 'Dumbbells'),
        ('band', 'Resistance Band'),
        ('mat', 'Exercise Mat'),
        ('other', 'Other'),
    ]

    name = models.CharField(max_length=150)

    category = models.ForeignKey(
        Category,
        on_delete=models.PROTECT,
        related_name='exercises'
    )

    description = models.TextField()

    instructions = models.TextField()

    muscle_group = models.CharField(max_length=100)

    difficulty = models.CharField(
        max_length=20,
        choices=DIFFICULTY_CHOICES
    )

    equipment = models.CharField(
        max_length=20,
        choices=EQUIPMENT_CHOICES,
        default='none'
    )

    image = models.ImageField(
        upload_to='exercises/',
        blank=True,
        null=True
    )

    video_url = models.URLField(blank=True)

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return self.name


# 3. Workout Plan

class WorkoutPlan(models.Model):

    LEVEL_CHOICES = [
        ('beginner', 'Beginner'),
        ('intermediate', 'Intermediate'),
        ('advanced', 'Advanced'),
    ]

    name = models.CharField(max_length=150)

    description = models.TextField()

    difficulty = models.CharField(
        max_length=20,
        choices=LEVEL_CHOICES
    )

    duration_weeks = models.PositiveIntegerField(
        default=4,
        validators=[MinValueValidator(1)]
    )

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='created_plans'
    )

    is_public = models.BooleanField(default=False)

    image = models.ImageField(
        upload_to='workout_plans/',
        blank=True,
        null=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return self.name


# 4. Workout Day

class WorkoutDay(models.Model):

    workout_plan = models.ForeignKey(
        WorkoutPlan,
        on_delete=models.CASCADE,
        related_name='days'
    )

    day_number = models.PositiveIntegerField(
        validators=[
            MinValueValidator(1),
            MaxValueValidator(7)
        ]
    )

    title = models.CharField(max_length=150)

    is_rest_day = models.BooleanField(default=False)

    class Meta:
        ordering = ['day_number']

        constraints = [
            models.UniqueConstraint(
                fields=['workout_plan', 'day_number'],
                name='unique_workout_day'
            )
        ]

    def __str__(self):
        return f'{self.workout_plan.name} - Day {self.day_number}'


# 5. Workout Exercise

class WorkoutExercise(models.Model):

    workout_day = models.ForeignKey(
        WorkoutDay,
        on_delete=models.CASCADE,
        related_name='workout_exercises'
    )

    exercise = models.ForeignKey(
        Exercise,
        on_delete=models.PROTECT
    )

    sets = models.PositiveIntegerField(
        default=3,
        validators=[MinValueValidator(1)]
    )

    reps = models.PositiveIntegerField(default=12)

    duration_seconds = models.PositiveIntegerField(
        default=0
    )

    rest_seconds = models.PositiveIntegerField(
        default=30
    )

    order = models.PositiveIntegerField(
        default=1
    )

    class Meta:
        ordering = ['order']

    def __str__(self):
        return self.exercise.name


# 6. Workout Session

class WorkoutSession(models.Model):

    STATUS_CHOICES = [
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='workout_sessions'
    )

    workout_day = models.ForeignKey(
        WorkoutDay,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    started_at = models.DateTimeField(
        auto_now_add=True
    )

    completed_at = models.DateTimeField(
        null=True,
        blank=True
    )

    duration_minutes = models.PositiveIntegerField(
        default=0
    )

    calories_burned = models.PositiveIntegerField(
        default=0,
        help_text='Estimated calories burned'
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='in_progress'
    )

    def __str__(self):
        return f'{self.user.username} - {self.started_at.date()}'


# 7. Exercise Log

class ExerciseLog(models.Model):

    session = models.ForeignKey(
        WorkoutSession,
        on_delete=models.CASCADE,
        related_name='exercise_logs'
    )

    exercise = models.ForeignKey(
        Exercise,
        on_delete=models.PROTECT
    )

    completed_sets = models.PositiveIntegerField(
        default=0
    )

    completed_reps = models.PositiveIntegerField(
        default=0
    )

    duration_seconds = models.PositiveIntegerField(
        default=0
    )

    is_completed = models.BooleanField(default=False)

    def __str__(self):
        return f'{self.session.user.username} - {self.exercise.name}'