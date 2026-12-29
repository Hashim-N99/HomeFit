from django.db import models
from django.conf import settings
from django.utils import timezone
from django.core.validators import MinValueValidator


class Progress(models.Model):

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='progress_records'
    )

    weight = models.FloatField(
        validators=[MinValueValidator(1)]
    )

    chest = models.FloatField(
        null=True,
        blank=True,
        validators=[MinValueValidator(1)]
    )

    waist = models.FloatField(
        null=True,
        blank=True,
        validators=[MinValueValidator(1)]
    )

    hips = models.FloatField(
        null=True,
        blank=True,
        validators=[MinValueValidator(1)]
    )

    arms = models.FloatField(
        null=True,
        blank=True,
        validators=[MinValueValidator(1)]
    )

    progress_image = models.ImageField(
        upload_to='progress/',
        null=True,
        blank=True
    )

    notes = models.TextField(blank=True)

    date = models.DateField(default=timezone.localdate)

    class Meta:
        ordering = ['-date']

    def __str__(self):
        return f'{self.user.username} - {self.date}'