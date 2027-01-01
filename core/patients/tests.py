from datetime import date, time, timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from appointments.models import Appointment
from departments.models import Department
from doctors.models import Doctor
from medical_records.models import MedicalRecord
from prescriptions.models import Prescription, PrescriptionItem
from .models import Patient

User = get_user_model()


class SinglePagePatientDashboardTests(TestCase):
    def setUp(self):
        self.department = Department.objects.create(name="Cardiology")
        self.other_department = Department.objects.create(name="Neurology")

        self.doctor_user = User.objects.create_user(
            username="doc@everwell.com",
            email="doc@everwell.com",
            password="Password123!",
            first_name="Alice",
            last_name="Smith",
            role=User.Role.DOCTOR,
        )
        self.doctor = Doctor.objects.create(
            user=self.doctor_user,
            department=self.department,
            qualification="MD",
            specialization="Cardiology",
            experience=10,
        )

        self.patient_user = User.objects.create_user(
            username="patient1@everwell.com",
            email="patient1@everwell.com",
            password="Password123!",
            first_name="John",
            last_name="Doe",
            role=User.Role.PATIENT,
        )
        self.patient = Patient.objects.create(
            user=self.patient_user,
            gender="Male",
            phone="9876543210",
            address="123 Health St",
            blood_group="O+",
        )

        self.other_patient_user = User.objects.create_user(
            username="patient2@everwell.com",
            email="patient2@everwell.com",
            password="Password123!",
            first_name="Jane",
            last_name="Roe",
            role=User.Role.PATIENT,
        )
        self.other_patient = Patient.objects.create(user=self.other_patient_user)

        self.appointment = Appointment.objects.create(
            patient=self.patient,
            doctor=self.doctor,
            appointment_date=date.today() + timedelta(days=2),
            appointment_time=time(10, 30),
            reason="Routine checkup",
        )
        Appointment.objects.create(
            patient=self.other_patient,
            doctor=self.doctor,
            appointment_date=date.today() + timedelta(days=3),
            appointment_time=time(11, 0),
            reason="Other patient visit",
        )

        self.prescription = Prescription.objects.create(
            patient=self.patient, doctor=self.doctor
        )
        PrescriptionItem.objects.create(
            prescription=self.prescription,
            medicine_name="Atorvastatin",
            dosage="10mg",
            frequency="Once daily",
            duration="30 days",
        )

        self.medical_record = MedicalRecord.objects.create(
            patient=self.patient,
            doctor=self.doctor,
            symptoms="Mild chest discomfort",
            diagnosis="Borderline hypertension",
            treatment="Lifestyle modification",
        )
        MedicalRecord.objects.create(
            patient=self.other_patient,
            doctor=self.doctor,
            symptoms="Secret symptom",
            diagnosis="Secret diagnosis",
            treatment="Secret treatment",
        )

    def test_dashboard_renders_single_page_sections_for_patient_only(self):
        self.client.force_login(self.patient_user)
        response = self.client.get(reverse("patient_dashboard"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'id="dashboard"')
        self.assertContains(response, 'id="book-appointment"')
        self.assertContains(response, 'id="appointments"')
        self.assertContains(response, 'id="prescriptions"')
        self.assertContains(response, 'id="medical-history"')
        self.assertContains(response, 'id="profileModalOverlay"')
        self.assertContains(response, f'action="{reverse("ai_chat")}"')
        self.assertContains(response, 'data-tooltip="Chat with Everwell AI"')
        self.assertContains(response, 'id="aiAssistantPanel"')
        self.assertContains(response, "Hello! Welcome to Everwell Hospital.")
        self.assertContains(response, "How can I book an appointment?")
        self.assertContains(response, "What is a healthy diet?")
        self.assertContains(response, "How can I maintain good health?")
        self.assertContains(response, "Atorvastatin")
        self.assertContains(response, "Borderline hypertension")
        self.assertNotContains(response, "Secret diagnosis")

    def test_role_protection_blocks_doctor_from_patient_views(self):
        self.client.force_login(self.doctor_user)
        self.assertEqual(self.client.get(reverse("patient_dashboard")).status_code, 403)
        self.assertEqual(
            self.client.post(reverse("edit_profile"), {}).status_code, 403
        )
        self.assertEqual(
            self.client.post(reverse("book_appointment"), {}).status_code, 403
        )

    def test_edit_profile_ajax_updates_user_and_patient(self):
        self.client.force_login(self.patient_user)
        response = self.client.post(
            reverse("edit_profile"),
            {
                "first_name": "Johnny",
                "last_name": "Updated",
                "email": "johnny@everwell.com",
                "date_of_birth": "1995-05-15",
                "gender": "Male",
                "phone": "+91 9123456789",
                "address": "456 Wellness Ave",
                "blood_group": "A+",
            },
            HTTP_X_REQUESTED_WITH="XMLHttpRequest",
        )

        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertTrue(payload["success"])
        self.assertEqual(payload["profile"]["full_name"], "Johnny Updated")

        self.patient_user.refresh_from_db()
        self.patient.refresh_from_db()
        self.assertEqual(self.patient_user.first_name, "Johnny")
        self.assertEqual(self.patient_user.email, "johnny@everwell.com")
        self.assertEqual(self.patient_user.username, "johnny@everwell.com")
        self.assertEqual(self.patient.blood_group, "A+")
        self.assertEqual(self.patient.address, "456 Wellness Ave")

    def test_edit_profile_ajax_rejects_invalid_data(self):
        self.client.force_login(self.patient_user)
        response = self.client.post(
            reverse("edit_profile"),
            {
                "first_name": "",
                "last_name": "Doe",
                "email": "not-an-email",
                "date_of_birth": (date.today() + timedelta(days=5)).strftime(
                    "%Y-%m-%d"
                ),
                "phone": "abc",
            },
            HTTP_X_REQUESTED_WITH="XMLHttpRequest",
        )

        self.assertEqual(response.status_code, 400)
        payload = response.json()
        self.assertFalse(payload["success"])
        self.assertIn("first_name", payload["errors"])
        self.assertIn("email", payload["errors"])
        self.assertIn("date_of_birth", payload["errors"])
        self.assertIn("phone", payload["errors"])

    def test_book_appointment_ajax_creates_appointment(self):
        self.client.force_login(self.patient_user)
        future_date = (date.today() + timedelta(days=4)).strftime("%Y-%m-%d")

        response = self.client.post(
            reverse("book_appointment"),
            {
                "department": str(self.department.id),
                "doctor": str(self.doctor.id),
                "appointment_date": future_date,
                "appointment_time": "14:30",
                "reason": "Follow-up consultation",
            },
            HTTP_X_REQUESTED_WITH="XMLHttpRequest",
        )

        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertTrue(payload["success"])
        self.assertEqual(payload["appointment"]["department"], "Cardiology")
        self.assertEqual(payload["appointment"]["status"], "PENDING")
        self.assertEqual(
            Appointment.objects.filter(
                patient=self.patient, reason="Follow-up consultation"
            ).count(),
            1,
        )

    def test_book_appointment_ajax_rejects_past_date(self):
        self.client.force_login(self.patient_user)
        past_date = (date.today() - timedelta(days=1)).strftime("%Y-%m-%d")

        response = self.client.post(
            reverse("book_appointment"),
            {
                "department": str(self.department.id),
                "doctor": str(self.doctor.id),
                "appointment_date": past_date,
                "appointment_time": "10:00",
                "reason": "Past date test",
            },
            HTTP_X_REQUESTED_WITH="XMLHttpRequest",
        )

        self.assertEqual(response.status_code, 400)
        payload = response.json()
        self.assertFalse(payload["success"])
        self.assertIn("appointment_date", payload["errors"])
