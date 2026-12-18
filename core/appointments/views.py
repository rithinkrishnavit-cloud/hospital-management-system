from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from django.contrib import messages
from datetime import datetime

from .models import Appointment
from patients.models import Patient
from doctors.models import Doctor
from departments.models import Department
from django.http import JsonResponse


@login_required
def book_appointment(request):

    departments = Department.objects.all()

    if request.method == "POST":

        department_id = request.POST.get("department")
        doctor_id = request.POST.get("doctor")
        appointment_date = request.POST.get("appointment_date")
        appointment_time = request.POST.get("appointment_time")
        reason = request.POST.get("reason")

        # Check empty fields
        if not all(
            [department_id, doctor_id, appointment_date, appointment_time, reason]
        ):
            messages.error(request, "Please fill all fields.")

        else:

            # Validate date and time
            try:
                appointment_date = datetime.strptime(
                    appointment_date, "%Y-%m-%d"
                ).date()

                appointment_time = datetime.strptime(appointment_time, "%H:%M").time()

            except ValueError:
                messages.error(request, "Invalid date or time.")

            else:

                if appointment_date < timezone.localdate():

                    messages.error(request, "Please select today or a future date.")

                else:

                    try:
                        patient = Patient.objects.get(user=request.user)

                        doctor = Doctor.objects.get(
                            pk=doctor_id, department_id=department_id
                        )

                        Appointment.objects.create(
                            patient=patient,
                            doctor=doctor,
                            appointment_date=appointment_date,
                            appointment_time=appointment_time,
                            reason=reason,
                        )

                        messages.success(request, "Appointment booked successfully!")

                    except Patient.DoesNotExist:

                        messages.error(request, "Patient profile not found.")

                    except Doctor.DoesNotExist:

                        messages.error(request, "Invalid doctor selection.")

    context = {
        "departments": departments,
    }

    return render(request, "appointments/book_appointment.html", context)


@login_required
def get_doctors(request,):

    department_id = request.GET.get("department_id")

    doctors = Doctor.objects.filter(department_id=department_id).select_related("user")

    doctor_list = []

    for doctor in doctors:
        doctor_list.append({
            "id": doctor.pk,
            "name": doctor.user.get_full_name()
        })

    return JsonResponse({"doctors": doctor_list})
