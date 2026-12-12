from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from accounts.models import User

# Extra section for our own fields: ("Section title", {"fields": (...)})
additional_info = ("Additional Info", {"fields": ("role", "phone")})


class CustomUserAdmin(UserAdmin):
    # Columns shown on the user list page
    list_display = ("username", "email", "role", "phone", "is_staff")

    # Filters shown on the user list page
    list_filter = ("role", "is_staff", "is_superuser", "is_active")

    # "Edit user" page: Django's default sections + our section
    fieldsets = UserAdmin.fieldsets + (additional_info,)

    # "Add user" page: Django's default sections + our section
    add_fieldsets = UserAdmin.add_fieldsets + (additional_info,)


# Connect the User model with its admin class
admin.site.register(User, CustomUserAdmin)
