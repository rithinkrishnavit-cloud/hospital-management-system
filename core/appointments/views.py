from django.shortcuts import render
from django.contrib.auth.decorators import login_required

from .models import Appointment
from patients.models import Patient
from doctors.models import Doctor
from departments.models import Department


@login_required
def book_appointment(request):

    departments = Department.objects.all()

    context = {
        "departments": departments,
    }

    return render(request, "appointments/book_appointment.html", context)
