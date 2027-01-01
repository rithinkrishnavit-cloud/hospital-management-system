from django.db import models
from patients.models import Patient


class ChatSession(models.Model):
    patient = models.ForeignKey(
        Patient, on_delete=models.CASCADE, related_name="ai_chats"
    )

    title = models.CharField(max_length=200, default="New Chat")

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title


class ChatMessage(models.Model):

    class Role(models.TextChoices):
        USER = "USER", "User"
        ASSISTANT = "ASSISTANT", "Assistant"

    chat = models.ForeignKey(
        ChatSession, on_delete=models.CASCADE, related_name="messages"
    )

    role = models.CharField(max_length=10, choices=Role.choices)

    message = models.TextField()

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.role
