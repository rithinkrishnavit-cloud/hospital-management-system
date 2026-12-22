from django.shortcuts import render, redirect
from accounts.views import role_required
from .models import Patient
from appointments.models import Appointment


@role_required("PATIENT")
def patient_dashboard(request):

    patient = Patient.objects.get(user=request.user)

    appointments = (
        Appointment.objects.filter(patient=patient)
        .select_related("doctor__user", "doctor__department")
        .order_by("-appointment_date", "-appointment_time")
    )

    total_appointments = appointments.count()

    pending_appointments = appointments.filter(status="PENDING").count()

    completed_appointments = appointments.filter(status="COMPLETED").count()

    return render(
        request,
        "patients/dashboard.html",
        {
            "patient": patient,
            "appointments": appointments,
            "total_appointments": total_appointments,
            "pending_appointments": pending_appointments,
            "completed_appointments": completed_appointments,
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
