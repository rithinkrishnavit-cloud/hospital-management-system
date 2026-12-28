from django.contrib import admin
from .models import MedicalRecord


# Ithinte purpose:
# - Django Admin-il Medical Records kaanam.
# - Patient, Doctor, Diagnosis details display cheyyam.
# - Patient name, Doctor name, Diagnosis enniva vechu search cheyyam.
# - Created date vechu filter cheyyam.

@admin.register(MedicalRecord)
class MedicalRecordAdmin(admin.ModelAdmin):

    list_display = (
        "id",
        "patient",
        "doctor",
        "diagnosis",
        "created_at",
    )

    search_fields = (
        "patient__user__first_name",
        "patient__user__last_name",
        "doctor__user__first_name",
        "doctor__user__last_name",
        "diagnosis",
    )

    list_filter = ("created_at",)
