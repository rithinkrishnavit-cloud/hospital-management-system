from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from patients.models import Patient

User = get_user_model()


class AIAssistantAccessTests(TestCase):
    def setUp(self):
        self.patient_user = User.objects.create_user(
            username="patient@everwell.com",
            password="Password123!",
            role=User.Role.PATIENT,
        )
        Patient.objects.create(user=self.patient_user)

        self.doctor_user = User.objects.create_user(
            username="doctor@everwell.com",
            password="Password123!",
            role=User.Role.DOCTOR,
        )

    def test_ai_assistant_requires_login(self):
        response = self.client.get(reverse("ai_chat"))

        self.assertEqual(response.status_code, 302)

    def test_ai_assistant_is_available_to_logged_in_patients(self):
        self.client.force_login(self.patient_user)

        response = self.client.get(reverse("ai_chat"))

        self.assertEqual(response.status_code, 200)

    def test_ai_assistant_blocks_non_patient_users(self):
        self.client.force_login(self.doctor_user)

        response = self.client.get(reverse("ai_chat"))

        self.assertEqual(response.status_code, 403)
