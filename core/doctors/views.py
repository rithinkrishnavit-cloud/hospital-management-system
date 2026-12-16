from django.shortcuts import render
from accounts.views import role_required
from .models import Doctor


@role_required("DOCTOR")
def doctor_dashboard(request):
    return render(request, "doctors/dashboard.html")



def doctor_list(request):
    doctors = Doctor.objects.all()
    return render(request, "doctors/doctors_list.html", {"doctors": doctors})
