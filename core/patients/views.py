from datetime import date, datetime
import re

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.core.validators import validate_email
from django.db import transaction
from django.http import JsonResponse
from django.shortcuts import render, redirect

from accounts.views import role_required
from .models import Patient
from appointments.models import Appointment
from prescriptions.models import Prescription
from medical_records.models import MedicalRecord

User = get_user_model()
PHONE_RE = re.compile(r"^[0-9+\-\s()]+$")


@role_required("PATIENT")
def patient_dashboard(request):

    patient = Patient.objects.select_related("user").get(user=request.user)

    appointments = (
        Appointment.objects.filter(patient=patient)
        .select_related("doctor__user", "doctor__department")
        .order_by("-appointment_date", "-appointment_time", "-created_at")
    )

    prescriptions = (
        Prescription.objects.filter(patient=patient)
        .select_related("doctor__user")
        .prefetch_related("items")
        .order_by("-created_at")
    )

    medical_records = (
        MedicalRecord.objects.filter(patient=patient)
        .select_related("doctor__user")
        .order_by("-created_at")
    )

    total_appointments = appointments.count()
    pending_appointments = appointments.filter(status="PENDING").count()
    completed_appointments = appointments.filter(status="COMPLETED").count()
    total_prescriptions = prescriptions.count()

    show_all_appointments = request.GET.get("view") == "all_appointments"
    recent_appointments = appointments if show_all_appointments else appointments[:5]

    recent_prescriptions = prescriptions[:5]
    recent_medical_records = medical_records[:5]

    return render(
        request,
        "patients/dashboard.html",
        {
            "patient": patient,
            "appointments": recent_appointments,
            "recent_appointments": recent_appointments,
            "show_all_appointments": show_all_appointments,
            "recent_prescriptions": recent_prescriptions,
            "recent_medical_records": recent_medical_records,
            "total_appointments": total_appointments,
            "pending_appointments": pending_appointments,
            "completed_appointments": completed_appointments,
            "total_prescriptions": total_prescriptions,
            "gender_choices": Patient.GENDER_CHOICES,
            "blood_group_choices": Patient.BLOOD_GROUP_CHOICES,
        },
    )


@role_required("PATIENT")
def edit_profile(request):

    patient = Patient.objects.select_related("user").get(user=request.user)
    user = patient.user
    is_ajax = request.headers.get("X-Requested-With") == "XMLHttpRequest"

    if request.method == "POST":
        first_name = request.POST.get("first_name", "").strip()
        last_name = request.POST.get("last_name", "").strip()
        email = request.POST.get("email", "").strip()
        date_of_birth_raw = request.POST.get("date_of_birth", "").strip()
        gender = request.POST.get("gender", "").strip()
        phone = request.POST.get("phone", "").strip()
        address = request.POST.get("address", "").strip()
        blood_group = request.POST.get("blood_group", "").strip()

        errors = {}

        if not first_name:
            errors["first_name"] = "First name is required."
        elif len(first_name) > 150:
            errors["first_name"] = "First name must be 150 characters or fewer."

        if not last_name:
            errors["last_name"] = "Last name is required."
        elif len(last_name) > 150:
            errors["last_name"] = "Last name must be 150 characters or fewer."

        old_email = user.email or ""
        sync_username = user.username.lower() == old_email.lower()

        if not email:
            errors["email"] = "Email address is required."
        else:
            try:
                validate_email(email)
            except ValidationError:
                errors["email"] = "Enter a valid email address."
            else:
                email_taken = (
                    User.objects.exclude(pk=user.pk)
                    .filter(email__iexact=email)
                    .exists()
                )
                username_taken = (
                    sync_username
                    and User.objects.exclude(pk=user.pk)
                    .filter(username__iexact=email)
                    .exists()
                )
                if email_taken or username_taken:
                    errors["email"] = "This email address is already in use."

        parsed_dob = None
        if date_of_birth_raw:
            try:
                parsed_dob = datetime.strptime(date_of_birth_raw, "%Y-%m-%d").date()
            except ValueError:
                errors["date_of_birth"] = "Enter a valid date of birth."
            else:
                if parsed_dob > date.today():
                    errors["date_of_birth"] = "Date of birth cannot be in the future."

        valid_genders = {choice[0] for choice in Patient.GENDER_CHOICES}
        if gender and gender not in valid_genders:
            errors["gender"] = "Select a valid gender."

        if phone:
            digits_only = re.sub(r"\D", "", phone)
            if len(phone) > 15:
                errors["phone"] = "Phone number must be 15 characters or fewer."
            elif not PHONE_RE.match(phone) or len(digits_only) < 7:
                errors["phone"] = "Enter a valid phone number."

        valid_blood_groups = {choice[0] for choice in Patient.BLOOD_GROUP_CHOICES}
        if blood_group and blood_group not in valid_blood_groups:
            errors["blood_group"] = "Select a valid blood group."

        if errors:
            if is_ajax:
                return JsonResponse(
                    {
                        "success": False,
                        "error": "Please fix the highlighted fields below.",
                        "errors": errors,
                    },
                    status=400,
                )
            return render(
                request,
                "patients/edit_profile.html",
                {
                    "patient": patient,
                    "errors": errors,
                    "form_data": {
                        "first_name": first_name,
                        "last_name": last_name,
                        "email": email,
                        "date_of_birth": date_of_birth_raw,
                        "gender": gender,
                        "phone": phone,
                        "address": address,
                        "blood_group": blood_group,
                    },
                    "gender_choices": Patient.GENDER_CHOICES,
                    "blood_group_choices": Patient.BLOOD_GROUP_CHOICES,
                },
                status=400,
            )

        with transaction.atomic():
            user.first_name = first_name
            user.last_name = last_name
            user.email = email
            update_fields = ["first_name", "last_name", "email"]
            if sync_username and user.username != email:
                user.username = email
                update_fields.append("username")
            user.save(update_fields=update_fields)

            patient.date_of_birth = parsed_dob
            patient.gender = gender
            patient.phone = phone
            patient.address = address
            patient.blood_group = blood_group
            patient.save()

        profile_data = {
            "first_name": user.first_name,
            "last_name": user.last_name,
            "full_name": f"{user.first_name} {user.last_name}".strip(),
            "email": user.email,
            "date_of_birth": (
                patient.date_of_birth.strftime("%Y-%m-%d")
                if patient.date_of_birth
                else ""
            ),
            "gender": patient.gender,
            "phone": patient.phone,
            "address": patient.address,
            "blood_group": patient.blood_group,
        }

        if is_ajax:
            return JsonResponse(
                {
                    "success": True,
                    "message": "Your profile has been updated successfully.",
                    "profile": profile_data,
                }
            )

        return redirect("patient_dashboard")

    return render(
        request,
        "patients/edit_profile.html",
        {
            "patient": patient,
            "errors": {},
            "form_data": {
                "first_name": user.first_name,
                "last_name": user.last_name,
                "email": user.email,
                "date_of_birth": (
                    patient.date_of_birth.strftime("%Y-%m-%d")
                    if patient.date_of_birth
                    else ""
                ),
                "gender": patient.gender,
                "phone": patient.phone,
                "address": patient.address,
                "blood_group": patient.blood_group,
            },
            "gender_choices": Patient.GENDER_CHOICES,
            "blood_group_choices": Patient.BLOOD_GROUP_CHOICES,
        },
    )
