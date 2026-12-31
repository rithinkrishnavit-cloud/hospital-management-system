from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from doctors.models import Doctor
from .models import Department

User = get_user_model()


class AdminDepartmentManagementTests(TestCase):
    def setUp(self):
        self.admin_user = User.objects.create_user(
            username="admin@everwell.com",
            email="admin@everwell.com",
            password="Password123!",
            role=User.Role.ADMIN,
        )
        self.patient_user = User.objects.create_user(
            username="patient@everwell.com",
            email="patient@everwell.com",
            password="Password123!",
            role=User.Role.PATIENT,
        )
        self.doctor_user = User.objects.create_user(
            username="doc@everwell.com",
            email="doc@everwell.com",
            password="Password123!",
            first_name="Alice",
            last_name="Smith",
            role=User.Role.DOCTOR,
        )

        self.cardiology = Department.objects.create(
            name="Cardiology", description="Heart and vascular care"
        )
        self.neurology = Department.objects.create(
            name="Neurology", description="Brain and nervous system"
        )
        Doctor.objects.create(
            user=self.doctor_user,
            department=self.cardiology,
            qualification="MD",
            specialization="Cardiology",
            experience=8,
        )

    def test_non_admin_cannot_access_department_management(self):
        self.client.force_login(self.patient_user)
        self.assertEqual(
            self.client.get(reverse("admin_departments")).status_code, 403
        )
        self.assertEqual(
            self.client.get(reverse("admin_add_department")).status_code, 403
        )
        self.assertEqual(
            self.client.post(
                reverse("admin_delete_department", args=[self.neurology.id])
            ).status_code,
            403,
        )

    def test_admin_departments_list_and_search(self):
        self.client.force_login(self.admin_user)
        response = self.client.get(reverse("admin_departments"), {"search": "Cardio"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Cardiology")
        self.assertNotContains(response, "Neurology")

    def test_admin_add_department_and_prevent_duplicate(self):
        self.client.force_login(self.admin_user)

        response = self.client.post(
            reverse("admin_add_department"),
            {"name": "Orthopedics", "description": "Bone and joint care"},
            follow=True,
        )
        self.assertEqual(response.status_code, 200)
        self.assertTrue(Department.objects.filter(name="Orthopedics").exists())
        self.assertContains(response, "Department added successfully.")

        dup_response = self.client.post(
            reverse("admin_add_department"),
            {"name": "orthopedics", "description": "Duplicate"},
        )
        self.assertEqual(dup_response.status_code, 200)
        self.assertContains(dup_response, "already exists")
        self.assertEqual(Department.objects.filter(name__iexact="Orthopedics").count(), 1)

    def test_admin_edit_department(self):
        self.client.force_login(self.admin_user)

        response = self.client.post(
            reverse("admin_edit_department", args=[self.neurology.id]),
            {"name": "Neurosciences", "description": "Updated neuro care"},
            follow=True,
        )
        self.assertEqual(response.status_code, 200)
        self.neurology.refresh_from_db()
        self.assertEqual(self.neurology.name, "Neurosciences")
        self.assertEqual(self.neurology.description, "Updated neuro care")
        self.assertContains(response, "Department updated successfully.")

    def test_admin_delete_department_protects_linked_doctors(self):
        self.client.force_login(self.admin_user)

        # Linked to a doctor -> blocked safely
        blocked = self.client.post(
            reverse("admin_delete_department", args=[self.cardiology.id]),
            follow=True,
        )
        self.assertEqual(blocked.status_code, 200)
        self.assertTrue(Department.objects.filter(id=self.cardiology.id).exists())
        self.assertTrue(Doctor.objects.filter(department=self.cardiology).exists())
        self.assertContains(blocked, "Cannot delete")

        # Unlinked -> deleted cleanly
        deleted = self.client.post(
            reverse("admin_delete_department", args=[self.neurology.id]),
            follow=True,
        )
        self.assertEqual(deleted.status_code, 200)
        self.assertFalse(Department.objects.filter(id=self.neurology.id).exists())
        self.assertContains(deleted, "deleted successfully")
