from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from patients.models import Patient
from .models import ChatMessage, ChatSession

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

    def test_ai_assistant_page_redirects_to_patient_portal(self):
        self.client.force_login(self.patient_user)

        response = self.client.get(reverse("ai_chat"))

        self.assertRedirects(response, reverse("patient_dashboard"))

    def test_ai_assistant_blocks_non_patient_users(self):
        self.client.force_login(self.doctor_user)

        response = self.client.get(reverse("ai_chat"))

        self.assertEqual(response.status_code, 403)

    @patch("ai_assistant.views.genai.Client")
    def test_patient_message_uses_existing_chat_backend_and_is_saved(self, mock_client):
        self.client.force_login(self.patient_user)
        mock_client.return_value.models.generate_content.return_value.text = (
            "Try to include vegetables in your meals."
        )

        response = self.client.post(
            reverse("ai_chat"),
            {"message": "What is a healthy diet?"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json()["response"], "Try to include vegetables in your meals."
        )
        chat = ChatSession.objects.get(pk=response.json()["chat_id"])
        self.assertEqual(chat.patient, self.patient_user.patient)
        self.assertEqual(chat.messages.count(), 2)
        self.assertEqual(
            chat.messages.get(role=ChatMessage.Role.USER).message,
            "What is a healthy diet?",
        )
        self.assertEqual(
            chat.messages.get(role=ChatMessage.Role.ASSISTANT).message,
            "Try to include vegetables in your meals.",
        )
