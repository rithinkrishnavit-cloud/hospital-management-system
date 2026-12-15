from django.shortcuts import render

# Create your views here.
from .models import Department


def department_list(request):
    departments = Department.objects.all()

    return render(
        request, "departments/department_list.html", {"departments": departments}
    )
