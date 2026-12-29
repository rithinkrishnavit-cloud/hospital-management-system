from django.shortcuts import render, redirect
from accounts.views import role_required
from .models import Patient
from appointments.models import Appointment
from prescriptions.models import Prescription
from medical_records.models import MedicalRecord


@role_required("PATIENT")
def patient_dashboard(request):

    patient = Patient.objects.get(user=request.user)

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
        },
    )


@role_required("PATIENT")
def edit_profile(request):

    patient = Patient.objects.get(user=request.user)

    if request.method == "POST":

        patient.date_of_birth = request.POST.get("date_of_birth") or None
        patient.gender = request.POST.get("gender")
        patient.phone = request.POST.get("phone")
        patient.address = request.POST.get("address")
        patient.blood_group = request.POST.get("blood_group")

        patient.save()

        return redirect("patient_dashboard")

    return render(request, "patients/edit_profile.html", {"patient": patient})
