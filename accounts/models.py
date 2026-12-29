from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator


class UserProfile(models.Model):

    GENDER_CHOICES = [
        ('male', 'Male'),
        ('female', 'Female'),
        ('other', 'Other'),
        ('unspecified', 'Prefer not to say'),
    ]

    GOAL_CHOICES = [
        ('weight_loss', 'Weight Loss'),
        ('muscle_gain', 'Muscle Gain'),
        ('fitness', 'General Fitness'),
        ('strength', 'Strength Improvement'),
        ('flexibility', 'Flexibility'),
    ]

    LEVEL_CHOICES = [
        ('beginner', 'Beginner'),
        ('intermediate', 'Intermediate'),
        ('advanced', 'Advanced'),
    ]

    ACTIVITY_CHOICES = [
        ('sedentary', 'Sedentary'),
        ('light', 'Lightly Active'),
        ('moderate', 'Moderately Active'),
        ('active', 'Very Active'),
    ]

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE
    )

    profile_image = models.ImageField(
        upload_to='profiles/',
        blank=True,
        null=True
    )

    date_of_birth = models.DateField(
        null=True,
        blank=True
    )

    gender = models.CharField(
        max_length=15,
        choices=GENDER_CHOICES,
        default='unspecified'
    )

    height = models.FloatField(
        null=True,
        blank=True,
        validators=[MinValueValidator(1)],
        help_text='Height in cm'
    )

    weight = models.FloatField(
        null=True,
        blank=True,
        validators=[MinValueValidator(1)],
        help_text='Weight in kg'
    )

    target_weight = models.FloatField(
        null=True,
        blank=True,
        validators=[MinValueValidator(1)]
    )

    fitness_goal = models.CharField(
        max_length=20,
        choices=GOAL_CHOICES,
        default='fitness'
    )

    fitness_level = models.CharField(
        max_length=20,
        choices=LEVEL_CHOICES,
        default='beginner'
    )

    activity_level = models.CharField(
        max_length=20,
        choices=ACTIVITY_CHOICES,
        default='light'
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    @property
    def bmi(self):
        if self.height and self.weight:
            height_m = self.height / 100
            return round(self.weight / height_m ** 2, 2)
        return None

    def __str__(self):
        return self.user.username