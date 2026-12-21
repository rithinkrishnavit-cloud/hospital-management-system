from django.urls import path
from accounts.views import register_patient, login_user, logout_user, admin_dashboard

urlpatterns = [
    path("register/", register_patient, name="register_patient"),
    path("login/", login_user, name="login"),
    path("logout/", logout_user, name="logout"),
    path("admin/dashboard/", admin_dashboard, name="admin_dashboard"),
]
