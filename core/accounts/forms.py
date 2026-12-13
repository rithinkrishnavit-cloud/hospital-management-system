# is the place where the data entered by the user is received and checked to see if it is correct.

from django import forms
from django.contrib.auth.forms import UserCreationForm
from accounts.models import User


class PatientRegistrationForm(UserCreationForm):

    first_name = forms.CharField(max_length=30)
    last_name = forms.CharField(max_length=30)
    email = forms.EmailField()

    class Meta:
        model = User
        fields = [
            "first_name",
            "last_name",
            "email",
        ]

    # Check duplicate email
    def clean_email(self):
        email = self.cleaned_data["email"]

        if User.objects.filter(email=email).exists():
            raise forms.ValidationError("Email already exists.")

        return email

    # Save patient details
    def save(self, commit=True):
        user = super().save(commit=False)

        user.username = self.cleaned_data["email"]
        user.first_name = self.cleaned_data["first_name"]
        user.last_name = self.cleaned_data["last_name"]
        user.email = self.cleaned_data["email"]

        # The role of the user object is set to PATIENT.
        user.role = User.Role.PATIENT

        if commit:
            user.save()

        return user
