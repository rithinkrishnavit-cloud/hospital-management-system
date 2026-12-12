from django.urls import path
from accounts.views import register_patient

urlpatterns = [
    path("register/", register_patient, name="register_patient"),
]