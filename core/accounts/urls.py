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
    admin_users,
    admin_user_detail,
    admin_edit_user,
    admin_toggle_user_status,
)
from departments.views import (
    admin_departments,
    admin_add_department,
    admin_edit_department,
    admin_delete_department,
)
from doctors.views import (
    admin_doctors,
    admin_add_doctor,
    admin_doctor_detail,
    admin_edit_doctor,
    admin_delete_doctor,
)

urlpatterns = [
    path("", landingpage, name="landingpage"),
    path("register/", register_patient, name="register_patient"),
    path("login/", login_user, name="login"),
    path("logout/", logout_user, name="logout"),
    path("admin/dashboard/", admin_dashboard, name="admin_dashboard"),
    path("admin/users/", admin_users, name="admin_users"),
    path("admin/users/<int:user_id>/", admin_user_detail, name="admin_user_detail"),
    path("admin/users/<int:user_id>/edit/", admin_edit_user, name="admin_edit_user"),
    path(
        "admin/users/<int:user_id>/toggle-status/",
        admin_toggle_user_status,
        name="admin_toggle_user_status",
    ),
    path("admin/doctors/", admin_doctors, name="admin_doctors"),
    path("admin/doctors/add/", admin_add_doctor, name="admin_add_doctor"),
    path("admin/doctors/<int:doctor_id>/", admin_doctor_detail, name="admin_doctor_detail"),
    path("admin/doctors/<int:doctor_id>/edit/", admin_edit_doctor, name="admin_edit_doctor"),
    path(
        "admin/doctors/<int:doctor_id>/delete/",
        admin_delete_doctor,
        name="admin_delete_doctor",
    ),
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
