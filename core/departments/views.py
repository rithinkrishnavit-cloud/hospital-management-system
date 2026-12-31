from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from accounts.views import role_required
from doctors.models import Doctor
from .models import Department


def department_list(request):
    departments = Department.objects.all()

    return render(
        request, "departments/department_list.html", {"departments": departments}
    )


# Admin: View and search all departments
@login_required
@role_required("ADMIN")
def admin_departments(request):

    search_query = request.GET.get("search", "").strip()

    departments = Department.objects.all().order_by("name")

    if search_query:
        departments = departments.filter(name__icontains=search_query)

    total_departments = Department.objects.count()

    context = {
        "departments": departments,
        "total_departments": total_departments,
        "search_query": search_query,
    }

    return render(request, "admin/departments.html", context)


# Admin: Add a new department
@login_required
@role_required("ADMIN")
def admin_add_department(request):

    name = ""
    description = ""

    if request.method == "POST":
        name = request.POST.get("name", "").strip()
        description = request.POST.get("description", "").strip()

        if not name:
            messages.error(request, "Department name is required.")
        elif Department.objects.filter(name__iexact=name).exists():
            messages.error(request, "A department with this name already exists.")
        else:
            Department.objects.create(name=name, description=description)
            messages.success(request, "Department added successfully.")
            return redirect("admin_departments")

    context = {
        "is_edit": False,
        "name": name,
        "description": description,
    }

    return render(request, "admin/department_form.html", context)


# Admin: Edit an existing department
@login_required
@role_required("ADMIN")
def admin_edit_department(request, department_id):

    department = get_object_or_404(Department, id=department_id)
    name = department.name
    description = department.description

    if request.method == "POST":
        name = request.POST.get("name", "").strip()
        description = request.POST.get("description", "").strip()

        if not name:
            messages.error(request, "Department name is required.")
        elif (
            Department.objects.filter(name__iexact=name)
            .exclude(pk=department.pk)
            .exists()
        ):
            messages.error(request, "A department with this name already exists.")
        else:
            department.name = name
            department.description = description
            department.save()
            messages.success(request, "Department updated successfully.")
            return redirect("admin_departments")

    context = {
        "is_edit": True,
        "department": department,
        "name": name,
        "description": description,
    }

    return render(request, "admin/department_form.html", context)


# Admin: Delete a department safely (prevent deleting if linked to doctors)
@login_required
@role_required("ADMIN")
def admin_delete_department(request, department_id):

    department = get_object_or_404(Department, id=department_id)

    if request.method == "POST":
        linked_doctors_count = Doctor.objects.filter(department=department).count()

        if linked_doctors_count > 0:
            messages.error(
                request,
                f"Cannot delete '{department.name}' because {linked_doctors_count} doctor(s) are assigned to it.",
            )
        else:
            department_name = department.name
            department.delete()
            messages.success(
                request, f"Department '{department_name}' deleted successfully."
            )

    return redirect("admin_departments")
