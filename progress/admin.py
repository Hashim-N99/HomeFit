from django.contrib import admin
from .models import Progress


@admin.register(Progress)
class ProgressAdmin(admin.ModelAdmin):

    list_display = (
        'user',
        'weight',
        'waist',
        'date'
    )

    search_fields = ('user__username',)

    list_filter = ('date',)