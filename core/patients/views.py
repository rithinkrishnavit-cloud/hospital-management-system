from django.shortcuts import render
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
