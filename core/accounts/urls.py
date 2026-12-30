from django.urls import path
from accounts.views import (
    landingpage,
    register_patient,
    login_user,
    logout_user,
    admin_dashboard,
    admin_appointments,
    admin_medical_records,
    admin_prescriptions,
)

urlpatterns = [
    path("", landingpage, name="landingpage"),
    path("register/", register_patient, name="register_patient"),
    path("login/", login_user, name="login"),
    path("logout/", logout_user, name="logout"),
    path("admin/dashboard/", admin_dashboard, name="admin_dashboard"),
    path("admin/appointments/", admin_appointments, name="admin_appointments"),
    path("admin/medical-records/", admin_medical_records, name="admin_medical_records"),
    path("admin/prescriptions/", admin_prescriptions, name="admin_prescriptions"),
]
