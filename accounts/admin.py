from django.contrib import admin
from .models import UserProfile


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):

    list_display = (
        'user',
        'fitness_goal',
        'fitness_level',
        'height',
        'weight'
    )

    search_fields = ('user__username',)

    list_filter = (
        'fitness_goal',
        'fitness_level'
    )