from django.urls import path
from . import views

urlpatterns = [
    path("add/", views.add_medical_record, name="add_medical_record"),
    path(
        "doctor-records/", views.doctor_medical_records, name="doctor_medical_records"
    ),
    path(
        "patient-history/",
        views.patient_medical_history,
        name="patient_medical_history",
    ),
]
