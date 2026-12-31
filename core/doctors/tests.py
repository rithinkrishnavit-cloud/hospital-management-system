from datetime import date, time, timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from appointments.models import Appointment
from departments.models import Department
from patients.models import Patient
from .models import Doctor

User = get_user_model()


class AdminDoctorManagementTests(TestCase):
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
            first_name="John",
            last_name="Doe",
            role=User.Role.PATIENT,
        )
        self.patient = Patient.objects.create(user=self.patient_user)

        self.cardiology = Department.objects.create(name="Cardiology")
        self.neurology = Department.objects.create(name="Neurology")

        self.doc_user = User.objects.create_user(
            username="alice@everwell.com",
            email="alice@everwell.com",
            password="Password123!",
            first_name="Alice",
            last_name="Smith",
            role=User.Role.DOCTOR,
        )
        self.doctor = Doctor.objects.create(
            user=self.doc_user,
            department=self.cardiology,
            qualification="MBBS, MD",
            specialization="Cardiology",
            experience=10,
        )

    def test_non_admin_cannot_access_manage_doctors(self):
        self.client.force_login(self.patient_user)
        self.assertEqual(self.client.get(reverse("admin_doctors")).status_code, 403)
        self.assertEqual(self.client.get(reverse("admin_add_doctor")).status_code, 403)
        self.assertEqual(
            self.client.post(
                reverse("admin_delete_doctor", args=[self.doctor.id])
            ).status_code,
            403,
        )

    def test_search_and_department_filter(self):
        self.client.force_login(self.admin_user)

        resp_search = self.client.get(reverse("admin_doctors"), {"search": "Alice"})
        self.assertEqual(resp_search.status_code, 200)
        self.assertContains(resp_search, "alice@everwell.com")

        resp_dept = self.client.get(
            reverse("admin_doctors"), {"department": str(self.neurology.id)}
        )
        self.assertEqual(resp_dept.status_code, 200)
        self.assertNotContains(resp_dept, "alice@everwell.com")

    def test_add_doctor_onboarding_and_validation(self):
        self.client.force_login(self.admin_user)

        # Password mismatch rejected
        mismatch = self.client.post(
            reverse("admin_add_doctor"),
            {
                "first_name": "Bob",
                "last_name": "Jones",
                "email": "bob@everwell.com",
                "password": "Password123!",
                "confirm_password": "DifferentPassword!",
                "department": str(self.neurology.id),
                "qualification": "MBBS, DM",
                "specialization": "Neurology",
                "experience": "7",
            },
        )
        self.assertEqual(mismatch.status_code, 200)
        self.assertContains(mismatch, "Passwords do not match.")
        self.assertFalse(User.objects.filter(email="bob@everwell.com").exists())

        # Valid creation
        ok = self.client.post(
            reverse("admin_add_doctor"),
            {
                "first_name": "Bob",
                "last_name": "Jones",
                "email": "bob@everwell.com",
                "password": "Password123!",
                "confirm_password": "Password123!",
                "department": str(self.neurology.id),
                "qualification": "MBBS, DM",
                "specialization": "Neurology",
                "experience": "7",
            },
            follow=True,
        )
        self.assertEqual(ok.status_code, 200)
        self.assertContains(ok, "Doctor added successfully.")
        new_user = User.objects.get(email="bob@everwell.com")
        self.assertEqual(new_user.role, User.Role.DOCTOR)
        self.assertTrue(
            Doctor.objects.filter(user=new_user, department=self.neurology).exists()
        )

    def test_edit_doctor_updates_user_and_profile(self):
        self.client.force_login(self.admin_user)

        resp = self.client.post(
            reverse("admin_edit_doctor", args=[self.doctor.id]),
            {
                "first_name": "Alicia",
                "last_name": "Smithson",
                "email": "alicia@everwell.com",
                "department": str(self.neurology.id),
                "qualification": "MBBS, MD, FACC",
                "specialization": "Neuro-Cardiology",
                "experience": "12",
            },
            follow=True,
        )
        self.assertEqual(resp.status_code, 200)
        self.doctor.refresh_from_db()
        self.doc_user.refresh_from_db()
        self.assertEqual(self.doc_user.first_name, "Alicia")
        self.assertEqual(self.doc_user.email, "alicia@everwell.com")
        self.assertEqual(self.doctor.department, self.neurology)
        self.assertEqual(self.doctor.experience, 12)

    def test_delete_doctor_blocks_when_appointments_exist(self):
        self.client.force_login(self.admin_user)

        Appointment.objects.create(
            patient=self.patient,
            doctor=self.doctor,
            appointment_date=date.today() + timedelta(days=2),
            appointment_time=time(10, 0),
            reason="Checkup",
        )

        blocked = self.client.post(
            reverse("admin_delete_doctor", args=[self.doctor.id]), follow=True
        )
        self.assertEqual(blocked.status_code, 200)
        self.assertTrue(Doctor.objects.filter(id=self.doctor.id).exists())
        self.assertContains(blocked, "Cannot delete")

        # Delete appointment, then doctor can be deleted cleanly
        Appointment.objects.filter(doctor=self.doctor).delete()
        deleted = self.client.post(
            reverse("admin_delete_doctor", args=[self.doctor.id]), follow=True
        )
        self.assertEqual(deleted.status_code, 200)
        self.assertFalse(Doctor.objects.filter(id=self.doctor.id).exists())
        self.assertFalse(User.objects.filter(id=self.doc_user.id).exists())


class DoctorPortalSidebarTests(TestCase):
    def setUp(self):
        self.department = Department.objects.create(name="Cardiology")
        self.doc_user = User.objects.create_user(
            username="doc@everwell.com",
            email="doc@everwell.com",
            password="Password123!",
            first_name="Alice",
            last_name="Smith",
            role=User.Role.DOCTOR,
        )
        self.doctor = Doctor.objects.create(
            user=self.doc_user,
            department=self.department,
            qualification="MBBS, MD",
            specialization="Cardiology",
            experience=10,
        )

    def test_doctor_pages_render_fixed_sidebar_and_dashboard_stats(self):
        self.client.force_login(self.doc_user)

        pages = [
            "doctor_dashboard",
            "doctor_appointments",
            "doctor_medical_records",
            "add_medical_record",
            "create_prescription",
        ]

        for url_name in pages:
            resp = self.client.get(reverse(url_name))
            self.assertEqual(resp.status_code, 200)
            self.assertContains(resp, "Everwell Doctor")
            self.assertContains(resp, "Dashboard")
            self.assertContains(resp, "My Appointments")
            self.assertContains(resp, "My Medical Records")
            self.assertContains(resp, "Add Medical Record")
            self.assertContains(resp, "Create Prescription")
            self.assertContains(resp, "Logout")
            self.assertContains(resp, "/doctor/appointments/")
            self.assertContains(resp, "/medical-records/doctor-records/")
            self.assertContains(resp, "/medical-records/add/")
            self.assertContains(resp, "/prescriptions/create/")
            self.assertContains(resp, 'aria-current="page"')

        dash = self.client.get(reverse("doctor_dashboard"))
        self.assertContains(dash, "Total Appointments")
        self.assertContains(dash, "Pending Appointments")
        self.assertContains(dash, "Completed Appointments")
        self.assertContains(dash, "Total Patients")
        self.assertContains(dash, 'id="doctorProfileDropdown"')
