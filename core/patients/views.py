from django.shortcuts import render
from accounts.views import role_required
from django.shortcuts import render
from .models import Patient


@role_required("PATIENT")
def patient_dashboard(request):

    patient = Patient.objects.get(user=request.user)

    return render(request, "patients/dashboard.html", {"patient": patient})
