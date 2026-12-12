from django.shortcuts import render, redirect
from django.contrib import messages
from accounts.forms import PatientRegistrationForm


def register_patient(request):
    """Handle patient registration."""
    if request.method == "POST":
        form = PatientRegistrationForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Registration successful! Please log in.")
            return redirect("login")
    else:
        form = PatientRegistrationForm()
    return render(request, "accounts/register.html", {"form": form})