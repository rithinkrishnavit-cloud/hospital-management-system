from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path("", include("accounts.urls")),
    path("admin/", admin.site.urls),
    # path("accounts/", include("accounts.urls")),
    path("patients/", include("patients.urls")),
    path("doctor/", include("doctors.urls")),
    path("departments/", include("departments.urls")),
    path("appointments/", include("appointments.urls")),
]
