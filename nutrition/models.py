from django.db import models
from django.conf import settings
from django.utils import timezone
from django.core.validators import MinValueValidator


# 1. Food

class Food(models.Model):

    name = models.CharField(max_length=150)

    calories = models.FloatField(
        validators=[MinValueValidator(0)]
    )

    protein = models.FloatField(
        default=0,
        validators=[MinValueValidator(0)]
    )

    carbohydrates = models.FloatField(
        default=0,
        validators=[MinValueValidator(0)]
    )

    fat = models.FloatField(
        default=0,
        validators=[MinValueValidator(0)]
    )

    image = models.ImageField(
        upload_to='foods/',
        null=True,
        blank=True
    )

    def __str__(self):
        return self.name


# 2. Food Log

class FoodLog(models.Model):

    MEAL_CHOICES = [
        ('breakfast', 'Breakfast'),
        ('lunch', 'Lunch'),
        ('dinner', 'Dinner'),
        ('snack', 'Snack'),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='food_logs'
    )

    food = models.ForeignKey(
        Food,
        on_delete=models.PROTECT
    )

    meal_type = models.CharField(
        max_length=20,
        choices=MEAL_CHOICES
    )

    quantity = models.FloatField(
        default=100,
        validators=[MinValueValidator(1)],
        help_text='Quantity in grams'
    )

    date = models.DateField(
        default=timezone.localdate
    )

    @property
    def total_calories(self):
        return round(
            self.food.calories * self.quantity / 100,
            2
        )

    def __str__(self):
        return f'{self.user.username} - {self.food.name}'


# 3. Water Log

class WaterLog(models.Model):

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='water_logs'
    )

    amount = models.PositiveIntegerField(
        validators=[MinValueValidator(1)],
        help_text='Water intake in ml'
    )

    date = models.DateField(
        default=timezone.localdate
    )

    time = models.TimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.user.username} - {self.amount} ml'