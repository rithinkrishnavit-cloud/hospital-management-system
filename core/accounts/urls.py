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
from departments.views import (
    admin_departments,
    admin_add_department,
    admin_edit_department,
    admin_delete_department,
)

urlpatterns = [
    path("", landingpage, name="landingpage"),
    path("register/", register_patient, name="register_patient"),
    path("login/", login_user, name="login"),
    path("logout/", logout_user, name="logout"),
    path("admin/dashboard/", admin_dashboard, name="admin_dashboard"),
    path("admin/departments/", admin_departments, name="admin_departments"),
    path("admin/departments/add/", admin_add_department, name="admin_add_department"),
    path(
        "admin/departments/<int:department_id>/edit/",
        admin_edit_department,
        name="admin_edit_department",
    ),
    path(
        "admin/departments/<int:department_id>/delete/",
        admin_delete_department,
        name="admin_delete_department",
    ),
    path("admin/appointments/", admin_appointments, name="admin_appointments"),
    path("admin/medical-records/", admin_medical_records, name="admin_medical_records"),
    path("admin/prescriptions/", admin_prescriptions, name="admin_prescriptions"),
]
