from django.contrib import admin
from .models import Doctor


@admin.register(Doctor)
class DoctorAdmin(admin.ModelAdmin):

    list_display = (
        "id",
        "get_first_name",
        "get_last_name",
        "get_email",
        "department",
        "qualification",
        "specialization",
        "experience",
    )

    list_display_links = ("id", "get_first_name")

    search_fields = (
        "user__first_name",
        "user__last_name",
        "user__email",
        "department__name",
        "specialization",
    )

    list_filter = (
        "department",
        "specialization",
        "experience",
    )

    ordering = ("id",)

    autocomplete_fields = ("user",)

    @admin.display(description="First Name")
    def get_first_name(self, obj):
        return obj.user.first_name

    @admin.display(description="Last Name")
    def get_last_name(self, obj):
        return obj.user.last_name

    @admin.display(description="Email")
    def get_email(self, obj):
        return obj.user.email
