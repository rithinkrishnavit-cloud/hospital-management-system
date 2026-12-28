from django.contrib import admin
from .models import Prescription, PrescriptionItem


class PrescriptionItemInline(admin.TabularInline):
    model = PrescriptionItem
    extra = 1


@admin.register(Prescription)
class PrescriptionAdmin(admin.ModelAdmin):

    list_display = ("id", "patient", "doctor", "created_at")

    search_fields = (
        "patient__user__first_name",
        "patient__user__last_name",
        "doctor__user__first_name",
        "doctor__user__last_name",
    )

    list_filter = ("created_at",)

    inlines = [PrescriptionItemInline]


@admin.register(PrescriptionItem)
class PrescriptionItemAdmin(admin.ModelAdmin):

    list_display = (
        "id",
        "prescription",
        "medicine_name",
        "dosage",
        "frequency",
        "duration",
    )

    search_fields = ("medicine_name",)
