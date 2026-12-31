from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.core.validators import validate_email
from django.db import transaction
from django.db.models import Q
from django.shortcuts import render, get_object_or_404, redirect

from accounts.views import role_required
from appointments.models import Appointment
from departments.models import Department
from medical_records.models import MedicalRecord
from prescriptions.models import Prescription
from .models import Doctor

User = get_user_model()


@role_required("DOCTOR")
def doctor_dashboard(request):

    doctor = get_object_or_404(Doctor, user=request.user)

    appointments = Appointment.objects.filter(doctor=doctor)

    total_appointments = appointments.count()

    pending_appointments = appointments.filter(status="PENDING").count()

    completed_appointments = appointments.filter(status="COMPLETED").count()

    total_patients = appointments.values("patient").distinct().count()

    recent_appointments = appointments.select_related("patient__user").order_by(
        "-appointment_date", "-appointment_time", "-created_at"
    )[:5]

    recent_medical_records = (
        MedicalRecord.objects.filter(doctor=doctor)
        .select_related("patient__user")
        .order_by("-created_at")[:5]
    )

    context = {
        "doctor": doctor,
        "total_appointments": total_appointments,
        "pending_appointments": pending_appointments,
        "completed_appointments": completed_appointments,
        "total_patients": total_patients,
        "recent_appointments": recent_appointments,
        "recent_medical_records": recent_medical_records,
    }

    return render(request, "doctors/dashboard.html", context)


def doctor_list(request):
    doctors = Doctor.objects.all()

    return render(request, "doctors/doctors_list.html", {"doctors": doctors})


@role_required("DOCTOR")
def doctor_appointments(request):

    doctor = get_object_or_404(Doctor, user=request.user)

    appointments = (
        Appointment.objects.filter(doctor=doctor)
        .select_related("patient__user", "doctor__department")
        .order_by("-appointment_date", "-appointment_time")
    )

    return render(request, "doctors/appointments.html", {"appointments": appointments})


@role_required("DOCTOR")
def update_appointment_status(request, appointment_id):

    doctor = get_object_or_404(Doctor, user=request.user)

    appointment = get_object_or_404(Appointment, id=appointment_id, doctor=doctor)

    if request.method == "POST":

        status = request.POST.get("status")

        if status in Appointment.Status.values:
            appointment.status = status
            appointment.save()

    return redirect("doctor_appointments")


# Admin: View, search, and filter all doctors
@login_required
@role_required("ADMIN")
def admin_doctors(request):

    search_query = request.GET.get("search", "").strip()
    department_filter = request.GET.get("department", "").strip()

    doctors = Doctor.objects.select_related("user", "department").order_by(
        "user__first_name", "user__last_name"
    )

    if search_query:
        doctors = doctors.filter(
            Q(user__first_name__icontains=search_query)
            | Q(user__last_name__icontains=search_query)
            | Q(user__email__icontains=search_query)
        )

    if department_filter.isdigit():
        doctors = doctors.filter(department_id=int(department_filter))

    total_doctors = Doctor.objects.count()
    departments = Department.objects.all().order_by("name")

    context = {
        "doctors": doctors,
        "total_doctors": total_doctors,
        "departments": departments,
        "search_query": search_query,
        "department_filter": department_filter,
    }

    return render(request, "admin/doctors.html", context)


# Admin: Add a new doctor (Step 1: User account with DOCTOR role, Step 2: Doctor profile)
@login_required
@role_required("ADMIN")
def admin_add_doctor(request):

    departments = Department.objects.all().order_by("name")

    first_name = ""
    last_name = ""
    email = ""
    department_id = ""
    qualification = ""
    specialization = ""
    experience_raw = ""

    if request.method == "POST":
        first_name = request.POST.get("first_name", "").strip()
        last_name = request.POST.get("last_name", "").strip()
        email = request.POST.get("email", "").strip()
        password = request.POST.get("password", "")
        confirm_password = request.POST.get("confirm_password", "")
        department_id = request.POST.get("department", "").strip()
        qualification = request.POST.get("qualification", "").strip()
        specialization = request.POST.get("specialization", "").strip()
        experience_raw = request.POST.get("experience", "").strip()

        if not all(
            [
                first_name,
                last_name,
                email,
                password,
                confirm_password,
                department_id,
                qualification,
                specialization,
                experience_raw,
            ]
        ):
            messages.error(request, "Please fill all required fields.")
        else:
            email_valid = True
            try:
                validate_email(email)
            except ValidationError:
                email_valid = False

            if not email_valid:
                messages.error(request, "Please enter a valid email address.")
            elif (
                User.objects.filter(email__iexact=email).exists()
                or User.objects.filter(username__iexact=email).exists()
            ):
                messages.error(request, "A user account with this email already exists.")
            elif password != confirm_password:
                messages.error(request, "Passwords do not match.")
            else:
                department = (
                    Department.objects.filter(id=department_id).first()
                    if department_id.isdigit()
                    else None
                )
                try:
                    experience = int(experience_raw)
                except ValueError:
                    experience = -1

                if not department:
                    messages.error(request, "Please select a valid department.")
                elif experience < 0:
                    messages.error(
                        request, "Experience must be a valid non-negative number."
                    )
                else:
                    with transaction.atomic():
                        user = User.objects.create_user(
                            username=email,
                            email=email,
                            password=password,
                            first_name=first_name,
                            last_name=last_name,
                            role=User.Role.DOCTOR,
                        )
                        Doctor.objects.create(
                            user=user,
                            department=department,
                            qualification=qualification,
                            specialization=specialization,
                            experience=experience,
                        )
                    messages.success(request, "Doctor added successfully.")
                    return redirect("admin_doctors")

    context = {
        "is_edit": False,
        "departments": departments,
        "first_name": first_name,
        "last_name": last_name,
        "email": email,
        "department_id": department_id,
        "qualification": qualification,
        "specialization": specialization,
        "experience": experience_raw,
    }

    return render(request, "admin/doctor_form.html", context)


# Admin: View single doctor details
@login_required
@role_required("ADMIN")
def admin_doctor_detail(request, doctor_id):

    doctor = get_object_or_404(
        Doctor.objects.select_related("user", "department"), id=doctor_id
    )

    context = {
        "doctor": doctor,
    }

    return render(request, "admin/doctor_detail.html", context)


# Admin: Edit an existing doctor and their User account
@login_required
@role_required("ADMIN")
def admin_edit_doctor(request, doctor_id):

    doctor = get_object_or_404(
        Doctor.objects.select_related("user", "department"), id=doctor_id
    )
    departments = Department.objects.all().order_by("name")

    first_name = doctor.user.first_name
    last_name = doctor.user.last_name
    email = doctor.user.email
    department_id = str(doctor.department_id)
    qualification = doctor.qualification
    specialization = doctor.specialization
    experience_raw = str(doctor.experience)

    if request.method == "POST":
        first_name = request.POST.get("first_name", "").strip()
        last_name = request.POST.get("last_name", "").strip()
        email = request.POST.get("email", "").strip()
        department_id = request.POST.get("department", "").strip()
        qualification = request.POST.get("qualification", "").strip()
        specialization = request.POST.get("specialization", "").strip()
        experience_raw = request.POST.get("experience", "").strip()

        if not all(
            [
                first_name,
                last_name,
                email,
                department_id,
                qualification,
                specialization,
                experience_raw,
            ]
        ):
            messages.error(request, "Please fill all required fields.")
        else:
            email_valid = True
            try:
                validate_email(email)
            except ValidationError:
                email_valid = False

            if not email_valid:
                messages.error(request, "Please enter a valid email address.")
            elif (
                User.objects.filter(email__iexact=email)
                .exclude(id=doctor.user.id)
                .exists()
            ):
                messages.error(request, "This email address is already in use.")
            else:
                department = (
                    Department.objects.filter(id=department_id).first()
                    if department_id.isdigit()
                    else None
                )
                try:
                    experience = int(experience_raw)
                except ValueError:
                    experience = -1

                if not department:
                    messages.error(request, "Please select a valid department.")
                elif experience < 0:
                    messages.error(
                        request, "Experience must be a valid non-negative number."
                    )
                else:
                    with transaction.atomic():
                        user = doctor.user
                        old_email = user.email or ""
                        sync_username = user.username.lower() == old_email.lower()

                        user.first_name = first_name
                        user.last_name = last_name
                        user.email = email
                        if (
                            sync_username
                            and not User.objects.filter(username__iexact=email)
                            .exclude(id=user.id)
                            .exists()
                        ):
                            user.username = email
                        user.save()

                        doctor.department = department
                        doctor.qualification = qualification
                        doctor.specialization = specialization
                        doctor.experience = experience
                        doctor.save()

                    messages.success(request, "Doctor updated successfully.")
                    return redirect("admin_doctors")

    context = {
        "is_edit": True,
        "doctor": doctor,
        "departments": departments,
        "first_name": first_name,
        "last_name": last_name,
        "email": email,
        "department_id": department_id,
        "qualification": qualification,
        "specialization": specialization,
        "experience": experience_raw,
    }

    return render(request, "admin/doctor_form.html", context)


# Admin: Delete a doctor safely (block if linked to appointments, medical records, or prescriptions)
@login_required
@role_required("ADMIN")
def admin_delete_doctor(request, doctor_id):

    doctor = get_object_or_404(Doctor.objects.select_related("user"), id=doctor_id)

    if request.method == "POST":
        has_appointments = Appointment.objects.filter(doctor=doctor).exists()
        has_records = MedicalRecord.objects.filter(doctor=doctor).exists()
        has_prescriptions = Prescription.objects.filter(doctor=doctor).exists()

        if has_appointments or has_records or has_prescriptions:
            messages.error(
                request,
                f"Cannot delete Dr. {doctor.user.get_full_name()} because they have existing appointments, medical records, or prescriptions.",
            )
        else:
            doctor_name = doctor.user.get_full_name() or doctor.user.email
            with transaction.atomic():
                user = doctor.user
                doctor.delete()
                user.delete()
            messages.success(request, f"Dr. {doctor_name} deleted successfully.")

    return redirect("admin_doctors")
