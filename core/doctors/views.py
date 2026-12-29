from django.shortcuts import render, get_object_or_404, redirect
from accounts.views import role_required
from .models import Doctor
from appointments.models import Appointment
from medical_records.models import MedicalRecord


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
