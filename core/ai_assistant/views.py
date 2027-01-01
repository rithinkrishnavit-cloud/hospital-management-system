from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from patients.models import Patient
from .models import ChatSession, ChatMessage
from google import genai
from django.conf import settings


@login_required
def chat(request):

    patient = Patient.objects.get(user=request.user)

    if request.method == "POST":

        message = request.POST.get("message")

        if not message:
            return JsonResponse({"error": "Please enter a message."}, status=400)

        # Create a new chat session
        chat_session = ChatSession.objects.create(patient=patient, title=message[:50])

        # Save patient message
        ChatMessage.objects.create(chat=chat_session, role="USER", message=message)

        # Connect to Gemini
        client = genai.Client(api_key=settings.GEMINI_API_KEY)

        response = client.models.generate_content(
            model="gemini-3.8-flash", contents=message
        )

        ai_response = response.text

        # Save AI response
        ChatMessage.objects.create(
            chat=chat_session, role="ASSISTANT", message=ai_response
        )

        return JsonResponse({"response": ai_response, "chat_id": chat_session.id})

    return render(request, "ai_assistant/chat.html")
