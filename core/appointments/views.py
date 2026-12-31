from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from django.contrib import messages
from datetime import datetime

from accounts.views import role_required
from .models import Appointment
from patients.models import Patient
from doctors.models import Doctor
from departments.models import Department
from django.http import JsonResponse


@role_required("PATIENT")
def book_appointment(request):

    departments = Department.objects.all().order_by("name")
    is_ajax = request.headers.get("X-Requested-With") == "XMLHttpRequest"

    if request.method == "POST":

        department_id = request.POST.get("department", "").strip()
        doctor_id = request.POST.get("doctor", "").strip()
        appointment_date_raw = request.POST.get("appointment_date", "").strip()
        appointment_time_raw = request.POST.get("appointment_time", "").strip()
        reason = request.POST.get("reason", "").strip()

        errors = {}

        if not department_id:
            errors["department"] = "Please select a department."
        if not doctor_id:
            errors["doctor"] = "Please select a doctor."
        if not appointment_date_raw:
            errors["appointment_date"] = "Please choose an appointment date."
        if not appointment_time_raw:
            errors["appointment_time"] = "Please choose an appointment time."
        if not reason:
            errors["reason"] = "Please enter a reason for your visit."

        if errors:
            error_msg = "Please fill all fields."
            if is_ajax:
                return JsonResponse(
                    {"success": False, "error": error_msg, "errors": errors},
                    status=400,
                )
            messages.error(request, error_msg)
        else:
            try:
                parsed_date = datetime.strptime(
                    appointment_date_raw, "%Y-%m-%d"
                ).date()
                parsed_time = datetime.strptime(
                    appointment_time_raw, "%H:%M"
                ).time()
            except ValueError:
                error_msg = "Invalid date or time."
                if is_ajax:
                    return JsonResponse(
                        {"success": False, "error": error_msg},
                        status=400,
                    )
                messages.error(request, error_msg)
            else:
                if parsed_date < timezone.localdate():
                    error_msg = "Please select today or a future date."
                    if is_ajax:
                        return JsonResponse(
                            {
                                "success": False,
                                "error": error_msg,
                                "errors": {"appointment_date": error_msg},
                            },
                            status=400,
                        )
                    messages.error(request, error_msg)
                else:
                    try:
                        patient = Patient.objects.get(user=request.user)
                        doctor = Doctor.objects.select_related(
                            "user", "department"
                        ).get(pk=doctor_id, department_id=department_id)

                        appointment = Appointment.objects.create(
                            patient=patient,
                            doctor=doctor,
                            appointment_date=parsed_date,
                            appointment_time=parsed_time,
                            reason=reason,
                        )

                        success_msg = "Appointment booked successfully!"
                        if is_ajax:
                            return JsonResponse(
                                {
                                    "success": True,
                                    "message": success_msg,
                                    "appointment": {
                                        "id": appointment.pk,
                                        "doctor_name": f"Dr. {doctor.user.first_name} {doctor.user.last_name}".strip(),
                                        "department": doctor.department.name,
                                        "appointment_date": appointment.appointment_date.strftime("%d-%m-%Y"),
                                        "appointment_time": appointment.appointment_time.strftime("%I:%M %p").lstrip("0"),
                                        "status": appointment.status,
                                        "status_display": appointment.get_status_display(),
                                    },
                                }
                            )
                        messages.success(request, success_msg)

                    except Patient.DoesNotExist:
                        error_msg = "Patient profile not found."
                        if is_ajax:
                            return JsonResponse(
                                {"success": False, "error": error_msg},
                                status=404,
                            )
                        messages.error(request, error_msg)

                    except Doctor.DoesNotExist:
                        error_msg = "Invalid doctor selection."
                        if is_ajax:
                            return JsonResponse(
                                {
                                    "success": False,
                                    "error": error_msg,
                                    "errors": {"doctor": error_msg},
                                },
                                status=400,
                            )
                        messages.error(request, error_msg)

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
