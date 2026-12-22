from django.urls import path
from . import views

urlpatterns = [
    path("dashboard/", views.patient_dashboard, name="patient_dashboard"),
    path("edit-profile/", views.edit_profile, name="edit_profile"),
]
