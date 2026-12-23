from django.urls import path
from . import views

urlpatterns = [
    path("dashboard/", views.doctor_dashboard, name="doctor_dashboard"),
    path("list/", views.doctor_list, name="doctor_list"),
    path("appointments/", views.doctor_appointments, name="doctor_appointments"),
    path(
        "appointments/update/<int:appointment_id>/",
        views.update_appointment_status,
        name="update_appointment_status",
    ),
]
