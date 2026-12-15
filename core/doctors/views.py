from django.shortcuts import render


def doctor_dashboard(request):
    return render(request, "doctors/dashboard.html")
