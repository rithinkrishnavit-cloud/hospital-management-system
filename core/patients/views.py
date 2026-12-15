from django.shortcuts import render
from accounts.views import role_required

@role_required("PATIENT")
def patient_dashboard(request):
    return render(request, "patients/dashboard.html")
