from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required

from accounts.views import role_required
from patients.models import Patient
from doctors.models import Doctor
from appointments.models import Appointment

from .models import Prescription, PrescriptionItem


# create in doctor
@login_required
@role_required("DOCTOR")
def create_prescription(request):

    doctor = get_object_or_404(Doctor, user=request.user)

    patients = (
        Patient.objects.filter(appointments__doctor=doctor)
        .select_related("user")
        .distinct()
    )

    if request.method == "POST":

        patient_id = request.POST.get("patient")

        patient = get_object_or_404(patients, id=patient_id)

        medicine_names = request.POST.getlist("medicine_name")
        dosages = request.POST.getlist("dosage")
        frequencies = request.POST.getlist("frequency")
        durations = request.POST.getlist("duration")

        if not medicine_names:
            messages.error(request, "Please add at least one medicine.")

        elif not (
            len(medicine_names) == len(dosages) == len(frequencies) == len(durations)
        ):
            messages.error(request, "Invalid medicine details.")

        else:
            prescription = Prescription.objects.create(patient=patient, doctor=doctor)

            for name, dosage, frequency, duration in zip(
                medicine_names, dosages, frequencies, durations
            ):

                if (
                    name.strip()
                    and dosage.strip()
                    and frequency.strip()
                    and duration.strip()
                ):
                    PrescriptionItem.objects.create(
                        prescription=prescription,
                        medicine_name=name.strip(),
                        dosage=dosage.strip(),
                        frequency=frequency.strip(),
                        duration=duration.strip(),
                    )

            if not PrescriptionItem.objects.filter(prescription=prescription).exists():
                prescription.delete()
                messages.error(request, "Please enter valid medicine details.")
            else:
                messages.success(request, "Prescription created successfully!")
                return redirect("create_prescription")

    return render(
        request, "prescriptions/create_prescription.html", {"patients": patients}
    )


# show own prescription in patient
@login_required
@role_required("PATIENT")
def patient_prescriptions(request):

    patient = get_object_or_404(Patient, user=request.user)

    prescriptions = (
        Prescription.objects.filter(patient=patient)
        .select_related("doctor__user")
        .prefetch_related("items")
        .order_by("-created_at")
    )

    return render(
        request,
        "prescriptions/patient_prescriptions.html",
        {"prescriptions": prescriptions},
    )
