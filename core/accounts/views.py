from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.views.decorators.http import require_POST
from django.core.exceptions import ValidationError
from django.core.validators import validate_email

from accounts.models import User
from typing import cast

from functools import wraps
from django.http import HttpResponseForbidden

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
            messages.error(request, "Please fill all fields.")
            return render(request, "accounts/register.html")

        # Check email format
        try:
            validate_email(email)
        except ValidationError:
            messages.error(request, "Enter a valid email address.")
            return render(request, "accounts/register.html")

        # Check duplicate email
        if User.objects.filter(email__iexact=email).exists():
            messages.error(request, "Email already exists.")
            return render(request, "accounts/register.html")

        # Check password match
        if password != confirm_password:
            messages.error(request, "Passwords do not match.")
            return render(request, "accounts/register.html")

        # Create patient account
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

        messages.success(request, "Registration successful! Please log in.")
        return redirect("login")

    return render(request, "accounts/register.html")


# User Login
def login_user(request):

    if request.method == "POST":

        email = request.POST.get("email", "").strip()
        password = request.POST.get("password", "")

        user = cast(
            User | None, authenticate(request, username=email, password=password)
        )

        if user is not None:

            login(request, user)

            if user.role == "ADMIN":
                return redirect("admin_dashboard")

            elif user.role == User.Role.DOCTOR:
                return redirect("doctor_dashboard")

            else:
                return redirect("patient_dashboard")

        else:
            messages.error(request, "Invalid email or password.")

    return render(request, "accounts/login.html")


# User Logout
@require_POST
def logout_user(request):

    logout(request)

    messages.success(request, "You have been logged out.")

    return redirect("login")


@login_required
@role_required("ADMIN")
def admin_dashboard(request):

    total_patients = Patient.objects.count()
    total_doctors = Doctor.objects.count()
    total_departments = Department.objects.count()
    total_appointments = Appointment.objects.count()

    # Get existing records
    patients = Patient.objects.select_related("user").all()
    doctors = Doctor.objects.select_related("user", "department").all()
    departments = Department.objects.all()

    medical_records = MedicalRecord.objects.select_related(
        "patient__user", "doctor__user"
    ).order_by("-created_at")[:5]

    context = {
        "total_patients": total_patients,
        "total_doctors": total_doctors,
        "total_departments": total_departments,
        "total_appointments": total_appointments,
        "patients": patients,
        "doctors": doctors,
        "departments": departments,
        "medical_records": medical_records,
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
