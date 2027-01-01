from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path("", include("accounts.urls")),
    path("admin/", admin.site.urls),
    path("patients/", include("patients.urls")),
    path("doctor/", include("doctors.urls")),
    path("departments/", include("departments.urls")),
    path("appointments/", include("appointments.urls")),
    path("medical-records/", include("medical_records.urls")),
    path("prescriptions/", include("prescriptions.urls")),
    path("ai-assistant/", include("ai_assistant.urls")),
]
