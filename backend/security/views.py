from django.conf import settings
from django.db import DatabaseError
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView
from .analyzer import analyze_event
from .models import SecurityEvent
from .permissions import HasLabAPIKey
from .serializers import SecurityEventCreateSerializer, SecurityEventSerializer

class HealthView(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]

    def get(self, request):
        return Response({"status": "ok", "service": "ai-web3-security-lab-api"})

class SecurityEventListCreateView(APIView):
    authentication_classes = []
    permission_classes = [HasLabAPIKey]

    def get(self, request):
        events = SecurityEvent.objects.all()[:100]
        return Response(SecurityEventSerializer(events, many=True).data)

    def post(self, request):
        serializer = SecurityEventCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        analysis = analyze_event(
            serializer.validated_data["event_type"],
            serializer.validated_data.get("context", ""),
        )
        event = serializer.save(severity=analysis.severity, explanation=analysis.explanation)
        return Response(SecurityEventSerializer(event).data, status=status.HTTP_201_CREATED)
