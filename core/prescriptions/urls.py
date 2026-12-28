from django.urls import path
from . import views

urlpatterns = [
    path("create/", views.create_prescription, name="create_prescription"),
    path("my-prescriptions/", views.patient_prescriptions, name="patient_prescriptions"),
]
