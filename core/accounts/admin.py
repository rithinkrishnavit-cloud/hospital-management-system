from django import forms
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.forms import UserCreationForm

from .models import User

# Custom Admin User Creation Form


class CustomUserCreationForm(UserCreationForm):

    username = forms.CharField(required=False, widget=forms.HiddenInput())

    email = forms.EmailField(required=True)

    class Meta(UserCreationForm.Meta):
        model = User
        fields = (
            "username",
            "first_name",
            "last_name",
            "email",
            "role",
        )

    def clean(self):
        cleaned_data = super().clean()

        # Automatically set username as email
        email = cleaned_data.get("email")

        if email:
            cleaned_data["username"] = email

        return cleaned_data


class CustomUserAdmin(UserAdmin):

    add_form = CustomUserCreationForm

    list_display = ("username", "email", "role", "is_staff")
    list_filter = ("role", "is_staff", "is_superuser", "is_active")

    # Existing user edit page
    fieldsets = UserAdmin.fieldsets + (("Additional Info", {"fields": ("role",)}),)

    # New user creation page
    add_fieldsets = (
        (
            None,
            {
                "classes": ("wide",),
                "fields": (
                    "username",
                    "password1",
                    "password2",
                ),
            },
        ),
        (
            "Additional Info",
            {
                "fields": (
                    "first_name",
                    "last_name",
                    "email",
                    "role",
                ),
            },
        ),
    )


admin.site.register(User, CustomUserAdmin)
