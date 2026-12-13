from typing import cast

from django.shortcuts import render, redirect
from django.contrib import messages
from accounts.models import User
from django.contrib.auth import authenticate, login, logout
from accounts.forms import PatientRegistrationForm


# Patient Registration
def register_patient(request):
    if request.method == "POST":

        # send data into form
        form = PatientRegistrationForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Registration successful! Please log in.")
            return redirect("login")
    else:
        form = PatientRegistrationForm()
    return render(request, "accounts/register.html", {"form": form})


# User Login
def login_user(request):

    if request.method == "POST":
        email = request.POST.get("email")
        password = request.POST.get("password")

        user = cast(User | None, authenticate(request, username=email, password=password))

        if user is not None:
            login(request, user)

            # check if user is admin
            if user.role == User.Role.ADMIN:
                return redirect("/admin/")
            # check if user is doctor
            elif user.role == User.Role.DOCTOR:
                return redirect("doctor_dashboard")
            # check if user is patient
            else:
                return redirect("patient_dashboard")

        else:
            messages.error(request, "Invalid email or password.")

    return render(request, "accounts/login.html")


# User Logout
def logout_user(request):
    logout(request)
    messages.success(request, "You have been logged out.")
    return redirect("login")
