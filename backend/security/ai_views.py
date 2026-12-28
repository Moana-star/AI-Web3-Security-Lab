from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.authentication import TokenAuthentication
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .ai_service import AIConfigurationError, explain_event
from .models import SecurityEvent
from .role_permissions import IsAnalystOrAdmin


class SecurityEventAIAnalysisView(APIView):
    authentication_classes = [TokenAuthentication]
    permission_classes = [IsAuthenticated, IsAnalystOrAdmin]

    def post(self, request, event_id):
        event = get_object_or_404(SecurityEvent, pk=event_id, owner=request.user)
        try:
            explanation = explain_event(event)
        except AIConfigurationError as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_503_SERVICE_UNAVAILABLE)
        except RuntimeError as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_502_BAD_GATEWAY)
        return Response({
            "event_id": str(event.pk),
            "provider": "groq-compatible",
            "analysis": explanation,
            "human_review_required": True,
            "actions_taken": [],
        })
