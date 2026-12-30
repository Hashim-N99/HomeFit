from django import forms
from django.forms import inlineformset_factory, BaseInlineFormSet

from .models import (
    WorkoutPlan,
    WorkoutDay,
    WorkoutExercise,
    Exercise
)


# =====================================
# 1. WORKOUT PLAN FORM
# =====================================

class WorkoutPlanForm(forms.ModelForm):

    class Meta:

        model = WorkoutPlan

        fields = [
            'name',
            'description',
            'difficulty',
            'duration_weeks',
            'is_public',
            'image',
        ]

        widgets = {

            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g. Full Body Workout'
            }),

            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'Describe your workout plan...',
                'rows': 4
            }),

            'difficulty': forms.Select(attrs={
                'class': 'form-control'
            }),

            'duration_weeks': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': 1,
                'max': 52
            }),

            'is_public': forms.CheckboxInput(attrs={
                'class': 'form-check-input'
            }),

            'image': forms.ClearableFileInput(attrs={
                'class': 'form-control',
                'accept': 'image/*'
            }),
        }

    def clean_duration_weeks(self):

        duration = self.cleaned_data['duration_weeks']

        if duration > 52:
            raise forms.ValidationError(
                'Workout duration cannot exceed 52 weeks.'
            )

        return duration


# =====================================
# 2. WORKOUT DAY FORM
# =====================================

class WorkoutDayForm(forms.ModelForm):

    class Meta:

        model = WorkoutDay

        fields = [
            'title',
            'is_rest_day',
        ]

        widgets = {

            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g. Upper Body Strength'
            }),

            'is_rest_day': forms.CheckboxInput(attrs={
                'class': 'form-check-input'
            }),
        }


# =====================================
# 3. WORKOUT EXERCISE FORM
# =====================================

class WorkoutExerciseForm(forms.ModelForm):

    class Meta:

        model = WorkoutExercise

        fields = [
            'exercise',
            'sets',
            'reps',
            'duration_seconds',
            'rest_seconds',
            'order',
        ]

        widgets = {

            'exercise': forms.Select(attrs={
                'class': 'form-control'
            }),

            'sets': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': 1
            }),

            'reps': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': 0
            }),

            'duration_seconds': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': 0
            }),

            'rest_seconds': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': 0
            }),

            'order': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': 1
            }),
        }

    def __init__(self, *args, **kwargs):

        super().__init__(*args, **kwargs)

        self.fields['exercise'].queryset = (
            Exercise.objects.order_by('name')
        )

        self.fields['duration_seconds'].label = (
            'Duration (seconds)'
        )

        self.fields['rest_seconds'].label = (
            'Rest (seconds)'
        )

    def clean(self):

        cleaned_data = super().clean()

        reps = cleaned_data.get('reps')
        duration = cleaned_data.get('duration_seconds')
        order = cleaned_data.get('order')

        # Validate repetitions and duration
        if reps is not None and duration is not None:

            if reps == 0 and duration == 0:

                raise forms.ValidationError(
                    'Enter repetitions or a duration.'
                )

            if reps > 0 and duration > 0:

                raise forms.ValidationError(
                    'An exercise cannot have both repetitions '
                    'and duration. Set one of them to zero.'
                )

        # Validate exercise order
        if order is not None and order < 1:

            self.add_error(
                'order',
                'Exercise order must be at least 1.'
            )

        return cleaned_data


# =====================================
# 4. FORMSET VALIDATION
# =====================================

class BaseWorkoutExerciseFormSet(BaseInlineFormSet):

    def clean(self):

        super().clean()

        if any(self.errors):
            return

        orders = set()

        for form in self.forms:

            if not form.cleaned_data:
                continue

            if form.cleaned_data.get('DELETE'):
                continue

            order = form.cleaned_data.get('order')

            if order is None:
                continue

            if order in orders:

                raise forms.ValidationError(
                    'Each exercise must have a unique order.'
                )

            orders.add(order)

        if self.instance.is_rest_day and orders:

            raise forms.ValidationError(
                'Exercises cannot be added to a rest day.'
            )


# =====================================
# 5. INLINE FORMSET
# =====================================

WorkoutExerciseFormSet = inlineformset_factory(

    WorkoutDay,

    WorkoutExercise,

    form=WorkoutExerciseForm,

    formset=BaseWorkoutExerciseFormSet,

    extra=1,

    can_delete=True,

    max_num=20,

    validate_max=True,
)