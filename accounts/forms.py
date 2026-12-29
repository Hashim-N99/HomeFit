from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from .models import UserProfile


# User Registration Form

class RegisterForm(UserCreationForm):

    first_name = forms.CharField(
        max_length=100,
        required=True
    )

    last_name = forms.CharField(
        max_length=100,
        required=False
    )

    email = forms.EmailField(required=True)

    class Meta:
        model = User

        fields = [
            'first_name',
            'last_name',
            'username',
            'email',
            'password1',
            'password2'
        ]

    def clean_email(self):
        email = self.cleaned_data['email'].strip().lower()

        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError(
                "This email is already registered."
            )

        return email


# Update User Information

class UserUpdateForm(forms.ModelForm):

    email = forms.EmailField(required=True)

    class Meta:
        model = User

        fields = [
            'first_name',
            'last_name',
            'email'
        ]

    def clean_email(self):
        email = self.cleaned_data['email'].strip().lower()

        if User.objects.filter(
            email__iexact=email
        ).exclude(pk=self.instance.pk).exists():

            raise forms.ValidationError(
                "This email is already registered."
            )

        return email


# Fitness Profile Form

class UserProfileForm(forms.ModelForm):

    class Meta:
        model = UserProfile

        fields = [
            'profile_image',
            'date_of_birth',
            'gender',
            'height',
            'weight',
            'target_weight',
            'fitness_goal',
            'fitness_level',
            'activity_level'
        ]

        widgets = {
            'date_of_birth': forms.DateInput(
                attrs={'type': 'date'},
                format='%Y-%m-%d'
            ),
            'height': forms.NumberInput(
                attrs={'placeholder': 'Height in cm'}
            ),
            'weight': forms.NumberInput(
                attrs={'placeholder': 'Weight in kg'}
            ),
            'target_weight': forms.NumberInput(
                attrs={'placeholder': 'Target weight in kg'}
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields['height'].required = True
        self.fields['weight'].required = True