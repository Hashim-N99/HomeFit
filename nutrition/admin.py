from django.contrib import admin
from .models import Food, FoodLog, WaterLog


@admin.register(Food)
class FoodAdmin(admin.ModelAdmin):

    list_display = (
        'name',
        'calories',
        'protein',
        'carbohydrates',
        'fat'
    )

    search_fields = ('name',)


@admin.register(FoodLog)
class FoodLogAdmin(admin.ModelAdmin):

    list_display = (
        'user',
        'food',
        'meal_type',
        'quantity',
        'date'
    )

    list_filter = ('meal_type', 'date')


@admin.register(WaterLog)
class WaterLogAdmin(admin.ModelAdmin):

    list_display = (
        'user',
        'amount',
        'date',
        'time'
    )