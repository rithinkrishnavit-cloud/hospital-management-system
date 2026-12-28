from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from accounts.views import role_required
from patients.models import Patient
from doctors.models import Doctor
from .models import MedicalRecord
from django.contrib.auth.decorators import login_required

# Ivide entha cheyyunnathu?
# - Login cheytha Doctor-ne identify cheyyum.
# - Patient list fetch cheyyum.
# - Form-il ninnu symptoms, diagnosis, treatment edukkum.
# - Optional medical report upload cheyyum.
# - Database-il MedicalRecord save cheyyum.


@role_required("DOCTOR")
def add_medical_record(request):

    doctor = Doctor.objects.get(user=request.user)

    # Ee doctor-ude appointments ulla patients mathram
    patients = (
        Patient.objects.filter(appointments__doctor=doctor)
        .select_related("user")
        .distinct()
    )

    if request.method == "POST":

        patient_id = request.POST.get("patient")
        symptoms = request.POST.get("symptoms", "").strip()
        diagnosis = request.POST.get("diagnosis", "").strip()
        treatment = request.POST.get("treatment", "").strip()
        medical_report = request.FILES.get("medical_report")

        if not patient_id or not symptoms or not diagnosis or not treatment:
            messages.error(request, "Please fill all required fields.")

        else:
            # Selected patient ee doctor-ude appointment list-il undo ennu verify cheyyunnu
            patient = get_object_or_404(patients, id=patient_id)

            MedicalRecord.objects.create(
                patient=patient,
                doctor=doctor,
                symptoms=symptoms,
                diagnosis=diagnosis,
                treatment=treatment,
                medical_report=medical_report,
            )

            messages.success(request, "Medical record added successfully!")
            return redirect("add_medical_record")

    return render(
        request,
        "medical_records/add_medical_record.html",
        {"patients": patients},
    )


# Ithu cheyyunnathu:
# - Login cheytha doctor-ne identify cheyyum.
# - Aa doctor create cheytha records mathram fetch cheyyum.
# - Latest records aadyam display cheyyum.


@login_required
@role_required("DOCTOR")
def doctor_medical_records(request):

    doctor = Doctor.objects.get(user=request.user)

    records = (
        MedicalRecord.objects.filter(doctor=doctor)
        .select_related("patient__user")
        .order_by("-created_at")
    )

    return render(request, "medical_records/doctor_records.html", {"records": records})


# Ithu:
# - Login cheytha patient-ne identify cheyyum.
# - Aa patient-inte medical records mathram fetch cheyyum.
# - Doctor name, department details koodi edukkum.
@role_required("PATIENT")
def patient_medical_history(request):

    patient = Patient.objects.get(user=request.user)

    records = (
        MedicalRecord.objects.filter(patient=patient)
        .select_related("doctor__user", "doctor__department")
        .order_by("-created_at")
    )

    return render(request, "medical_records/patient_history.html", {"records": records})
