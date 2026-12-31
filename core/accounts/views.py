from django.core.management import templates
from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.views.decorators.http import require_POST
from django.core.exceptions import ValidationError
from django.core.validators import validate_email

from accounts.models import User
from typing import cast

from functools import wraps
from django.http import HttpResponseForbidden, JsonResponse

from patients.models import Patient

from django.contrib.auth.decorators import login_required
from django.shortcuts import render

from patients.models import Patient
from doctors.models import Doctor
from departments.models import Department
from appointments.models import Appointment

from medical_records.models import MedicalRecord

# Ithu multiple search conditions combine cheyyan use cheyyunnathaanu.
# Admin search box-il oru name type cheythal Patient name, Doctor name, Diagnosis ennivayil match undo ennu check cheyyum.
from django.db.models import Q

from prescriptions.models import Prescription

from django.db.models import Count

# Date value month basis-il group cheyyan use cheyyunnu.
from django.db.models.functions import TruncMonth


def landingpage(request):
    departments = Department.objects.all().order_by("name")
    doctors = Doctor.objects.select_related("user", "department").order_by(
        "user__first_name", "user__last_name"
    )

    context = {
        "departments": departments,
        "doctors": doctors,
    }
    return render(request, "landingpage/landingpage.html", context)


# Check user login and role
def role_required(role):

    def decorator(view_func):

        @wraps(view_func)
        def wrapper(request, *args, **kwargs):

            # Check user login
            if not request.user.is_authenticated:
                return redirect("login")

            # Check user role
            if request.user.role != role:
                return HttpResponseForbidden("Access Denied")

            return view_func(request, *args, **kwargs)

        return wrapper

    return decorator


# Patient Registration
def register_patient(request):

    if request.method == "POST":
        is_ajax = request.headers.get("X-Requested-With") == "XMLHttpRequest"

        # Get data from HTML form
        first_name = request.POST.get("first_name", "").strip()
        last_name = request.POST.get("last_name", "").strip()
        email = request.POST.get("email", "").strip()
        password = request.POST.get("password", "")
        confirm_password = request.POST.get("confirm_password", "")

        # Check empty fields
        if (
            not first_name
            or not last_name
            or not email
            or not password
            or not confirm_password
        ):
            error_msg = "Please fill all fields."
            if is_ajax:
                return JsonResponse({"success": False, "error": error_msg}, status=400)
            messages.error(request, error_msg)
            return render(request, "accounts/register.html")

        # Check email format
        try:
            validate_email(email)
        except ValidationError:
            error_msg = "Enter a valid email address."
            if is_ajax:
                return JsonResponse({"success": False, "error": error_msg}, status=400)
            messages.error(request, error_msg)
            return render(request, "accounts/register.html")

        # Check duplicate email
        if User.objects.filter(email__iexact=email).exists():
            error_msg = "Email already exists."
            if is_ajax:
                return JsonResponse({"success": False, "error": error_msg}, status=400)
            messages.error(request, error_msg)
            return render(request, "accounts/register.html")

        # Check password match
        if password != confirm_password:
            error_msg = "Passwords do not match."
            if is_ajax:
                return JsonResponse({"success": False, "error": error_msg}, status=400)
            messages.error(request, error_msg)
            return render(request, "accounts/register.html")

        # Create patient account
        user = User.objects.create_user(
            username=email,
            first_name=first_name,
            last_name=last_name,
            email=email,
            password=password,
            role=User.Role.PATIENT,
        )

        # Create patient profile
        Patient.objects.create(user=user)

        success_msg = "Registration successful! Please log in."
        if is_ajax:
            return JsonResponse({"success": True, "message": success_msg})
        messages.success(request, success_msg)
        return redirect("login")

    return render(request, "accounts/register.html")


# User Login
def login_user(request):

    if request.method == "POST":
        is_ajax = request.headers.get("X-Requested-With") == "XMLHttpRequest"

        email = request.POST.get("email", "").strip()
        password = request.POST.get("password", "")

        user = cast(
            User | None, authenticate(request, username=email, password=password)
        )

        if user is not None:

            login(request, user)

            if user.role == "ADMIN":
                redirect_url = "admin_dashboard"
            elif user.role == User.Role.DOCTOR:
                redirect_url = "doctor_dashboard"
            else:
                redirect_url = "patient_dashboard"

            if is_ajax:
                from django.urls import reverse
                return JsonResponse({"success": True, "redirect_url": reverse(redirect_url)})
            return redirect(redirect_url)

        else:
            error_msg = "Invalid email or password."
            if is_ajax:
                return JsonResponse({"success": False, "error": error_msg}, status=400)
            messages.error(request, error_msg)

    return render(request, "accounts/login.html")


# User Logout
@require_POST
def logout_user(request):

    logout(request)

    messages.success(request, "You have been logged out.")

    return redirect("landingpage")


@login_required
@role_required("ADMIN")
def admin_dashboard(request):

    # Hospital Overview
    total_patients = Patient.objects.count()
    total_doctors = Doctor.objects.count()
    total_departments = Department.objects.count()
    total_appointments = Appointment.objects.count()

    # Existing Lists
    patients = Patient.objects.select_related("user").all()

    doctors = Doctor.objects.select_related("user", "department").all()

    departments = Department.objects.all()

    medical_records = MedicalRecord.objects.select_related(
        "patient__user", "doctor__user"
    ).order_by("-created_at")[:5]

    # Appointment Status Statistics
    status_statistics = []

    for status, label in Appointment.Status.choices:

        total = Appointment.objects.filter(status=status).count()

        status_statistics.append(
            {
                "status": status,
                "label": label,
                "total": total,
            }
        )

    # Department-wise Appointment Statistics
    department_statistics = (
        Department.objects.values("name")
        .annotate(appointment_count=Count("doctor__appointments", distinct=True))
        .order_by("-appointment_count")
    )

    # Department Chart Data
    department_chart_data = [
        {
            "name": department["name"],
            "total": department["appointment_count"],
        }
        for department in department_statistics
    ]

    # Monthly Appointment Statistics
    monthly_statistics = (
        Appointment.objects.annotate(month=TruncMonth("appointment_date"))
        .values("month")
        .annotate(total=Count("id"))
        .order_by("month")
    )

    # Monthly Chart Data
    monthly_chart_data = [
        {
            "month": item["month"].strftime("%B %Y"),
            "total": item["total"],
        }
        for item in monthly_statistics
    ]

    # Context
    context = {
        "total_patients": total_patients,
        "total_doctors": total_doctors,
        "total_departments": total_departments,
        "total_appointments": total_appointments,
        "patients": patients,
        "doctors": doctors,
        "departments": departments,
        "medical_records": medical_records,
        "status_statistics": status_statistics,
        "department_statistics": department_statistics,
        "department_chart_data": department_chart_data,
        "monthly_statistics": monthly_statistics,
        "monthly_chart_data": monthly_chart_data,
    }

    return render(request, "admin/dashboard.html", context)


# Ivide entha nadakkunnathu?
# - Admin status change cheythu submit cheyyumbol POST request varum.
# - Appointment ID use cheythu appointment kandupidikkum.
# - Puthiya status save cheyyum.
# - Pinne appointments page-lekku redirect cheyyum.
@login_required
@role_required("ADMIN")
def admin_appointments(request):

    if request.method == "POST":

        appointment_id = request.POST.get("appointment_id")
        status = request.POST.get("status")

        appointment = Appointment.objects.get(id=appointment_id)

        if status in Appointment.Status.values:
            appointment.status = status
            appointment.save()

        return redirect("admin_appointments")

    appointments = Appointment.objects.select_related(
        "patient__user", "doctor__user", "doctor__department"
    ).order_by("-appointment_date", "-appointment_time")

    context = {
        "appointments": appointments,
    }

    return render(request, "admin/appointments.html", context)


@login_required
@role_required("ADMIN")
def admin_medical_records(request):

    search_query = request.GET.get("search", "").strip()
    start_date = request.GET.get("start_date", "")
    end_date = request.GET.get("end_date", "")

    records = MedicalRecord.objects.select_related(
        "patient__user", "doctor__user", "doctor__department"
    ).order_by("-created_at")

    # Search by diagnosis, patient name or doctor name
    if search_query:
        records = records.filter(
            Q(diagnosis__icontains=search_query)
            | Q(patient__user__first_name__icontains=search_query)
            | Q(patient__user__last_name__icontains=search_query)
            | Q(doctor__user__first_name__icontains=search_query)
            | Q(doctor__user__last_name__icontains=search_query)
        )

    # Filter by created date
    if start_date:
        records = records.filter(created_at__date__gte=start_date)

    if end_date:
        records = records.filter(created_at__date__lte=end_date)

    context = {
        "records": records,
        "search_query": search_query,
        "start_date": start_date,
        "end_date": end_date,
    }

    return render(request, "admin/medical_records.html", context)


@login_required
@role_required("ADMIN")
def admin_prescriptions(request):

    prescriptions = (
        Prescription.objects.select_related("patient__user", "doctor__user")
        .prefetch_related("items")
        .order_by("-created_at")
    )

    context = {
        "prescriptions": prescriptions,
    }

    return render(request, "admin/prescriptions.html", context)


# Admin: View, search, and filter all users
@login_required
@role_required("ADMIN")
def admin_users(request):

    search_query = request.GET.get("search", "").strip()
    role_filter = request.GET.get("role", "").strip()

    users = User.objects.all().order_by("-date_joined", "id")

    # Search by first name, last name, or email
    if search_query:
        users = users.filter(
            Q(first_name__icontains=search_query)
            | Q(last_name__icontains=search_query)
            | Q(email__icontains=search_query)
        )

    # Filter by role (ADMIN, DOCTOR, PATIENT)
    if role_filter in User.Role.values:
        users = users.filter(role=role_filter)

    total_users = User.objects.count()

    context = {
        "users": users,
        "total_users": total_users,
        "search_query": search_query,
        "role_filter": role_filter,
        "role_choices": User.Role.choices,
    }

    return render(request, "admin/users.html", context)


# Admin: View single user details (no password fields exposed)
@login_required
@role_required("ADMIN")
def admin_user_detail(request, user_id):

    from django.shortcuts import get_object_or_404

    target_user = get_object_or_404(User, id=user_id)

    context = {
        "target_user": target_user,
    }

    return render(request, "admin/user_detail.html", context)


# Admin: Edit user details (first_name, last_name, email, role, is_active)
@login_required
@role_required("ADMIN")
def admin_edit_user(request, user_id):

    from django.shortcuts import get_object_or_404

    target_user = get_object_or_404(User, id=user_id)

    first_name = target_user.first_name
    last_name = target_user.last_name
    email = target_user.email
    role = target_user.role
    is_active = target_user.is_active

    if request.method == "POST":
        first_name = request.POST.get("first_name", "").strip()
        last_name = request.POST.get("last_name", "").strip()
        email = request.POST.get("email", "").strip()
        role = request.POST.get("role", "").strip()
        is_active = request.POST.get("is_active") == "on"

        # Prevent logged-in admin from deactivating their own account
        if target_user.id == request.user.id and not is_active:
            messages.error(request, "You cannot deactivate your own admin account.")
        elif not first_name or not last_name or not email:
            messages.error(request, "First name, last name, and email are required.")
        elif role not in User.Role.values:
            messages.error(request, "Please select a valid role.")
        else:
            email_valid = True
            try:
                validate_email(email)
            except ValidationError:
                email_valid = False

            if not email_valid:
                messages.error(request, "Please enter a valid email address.")
            elif User.objects.filter(email__iexact=email).exclude(id=target_user.id).exists():
                messages.error(request, "This email address is already in use.")
            else:
                old_email = target_user.email or ""
                sync_username = target_user.username.lower() == old_email.lower()

                target_user.first_name = first_name
                target_user.last_name = last_name
                target_user.email = email
                target_user.role = role
                target_user.is_active = is_active

                if sync_username and not User.objects.filter(username__iexact=email).exclude(id=target_user.id).exists():
                    target_user.username = email

                target_user.save()
                messages.success(request, "User details updated successfully.")
                return redirect("admin_users")

    context = {
        "target_user": target_user,
        "first_name": first_name,
        "last_name": last_name,
        "email": email,
        "role": role,
        "is_active": is_active,
        "role_choices": User.Role.choices,
    }

    return render(request, "admin/user_form.html", context)


# Admin: Activate or deactivate a user account
@login_required
@role_required("ADMIN")
def admin_toggle_user_status(request, user_id):

    from django.shortcuts import get_object_or_404

    target_user = get_object_or_404(User, id=user_id)

    if request.method == "POST":
        if target_user.id == request.user.id:
            messages.error(request, "You cannot deactivate your own admin account.")
        else:
            target_user.is_active = not target_user.is_active
            target_user.save(update_fields=["is_active"])
            if target_user.is_active:
                messages.success(
                    request, f"Account for '{target_user.email}' has been activated."
                )
            else:
                messages.success(
                    request, f"Account for '{target_user.email}' has been deactivated."
                )

    return redirect("admin_users")
