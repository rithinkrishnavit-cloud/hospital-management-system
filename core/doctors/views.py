from django.shortcuts import render
from accounts.views import role_required


@role_required("DOCTOR")
def doctor_dashboard(request):
    return render(request, "doctors/dashboard.html")
