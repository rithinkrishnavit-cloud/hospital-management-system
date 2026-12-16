from django.shortcuts import render
from accounts.views import role_required
from .models import Doctor
from django.shortcuts import render, get_object_or_404
from .models import Doctor


@role_required("DOCTOR")
def doctor_dashboard(request):

    doctor = get_object_or_404(Doctor, user=request.user)

    return render(request, "doctors/dashboard.html", {"doctor": doctor})


def doctor_list(request):
    doctors = Doctor.objects.all()
    return render(request, "doctors/doctors_list.html", {"doctors": doctors})
