from django.db import connection, transaction, OperationalError
from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.authentication import TokenAuthentication
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from .analyzer import analyze_event
from .models import SecurityEvent, SecurityEventAudit
from .permissions import HasLabAPIKey, HasLabAPIKeyOrAnalyst
from .serializers import (
    SecurityEventAuditSerializer,
    SecurityEventCreateSerializer,
    SecurityEventReviewSerializer,
    SecurityEventSerializer,
)


def events_visible_to(request):
    """Token users see only their own records; the DEBUG shared key sees legacy unowned rows."""
    if request.user and request.user.is_authenticated:
        return SecurityEvent.objects.filter(owner=request.user)
    return SecurityEvent.objects.filter(owner__isnull=True)


class HealthView(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]

    def get(self, request):
        try:
            with connection.cursor() as cursor:
                cursor.execute("SELECT 1")
                cursor.fetchone()
        except OperationalError:
            return Response(
                {"status": "degraded", "service": "ai-web3-security-lab-api", "database": "unavailable"},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )
        return Response({
            "status": "ok",
            "service": "ai-web3-security-lab-api",
            "database": "connected",
        })


class SecurityEventListCreateView(APIView):
    authentication_classes = [TokenAuthentication]
    permission_classes = [HasLabAPIKey]

    def get(self, request):
        events = events_visible_to(request)[:100]
        return Response(SecurityEventSerializer(events, many=True).data)

    def post(self, request):
        serializer = SecurityEventCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        analysis = analyze_event(
            serializer.validated_data["event_type"],
            serializer.validated_data.get("context", ""),
        )
        owner = request.user if request.user.is_authenticated else None
        event = serializer.save(
            owner=owner,
            severity=analysis.severity,
            explanation=analysis.explanation,
        )
        return Response(SecurityEventSerializer(event).data, status=status.HTTP_201_CREATED)


class SecurityEventReviewView(APIView):
    """Record an authorized review-state transition and audit entry atomically."""
    authentication_classes = [TokenAuthentication]
    permission_classes = [HasLabAPIKeyOrAnalyst]

    def post(self, request, event_id):
        serializer = SecurityEventReviewSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        new_status = serializer.validated_data["status"]
        note = serializer.validated_data.get("note", "").strip()

        with transaction.atomic():
            event = get_object_or_404(
                events_visible_to(request).select_for_update(), pk=event_id
            )
            if new_status == event.status:
                return Response({
                    "detail": f"Event is already {new_status}.",
                    "event": SecurityEventSerializer(event).data,
                }, status=status.HTTP_200_OK)

            previous_status = event.status
            event.status = new_status
            event.save(update_fields=["status"])
            audit = SecurityEventAudit.objects.create(
                event=event,
                previous_status=previous_status,
                new_status=new_status,
                note=note,
                actor=request.user.get_username() if request.user.is_authenticated else "shared_api_key",
            )

        return Response({
            "event": SecurityEventSerializer(event).data,
            "audit": SecurityEventAuditSerializer(audit).data,
        }, status=status.HTTP_200_OK)


class SecurityEventHistoryView(APIView):
    authentication_classes = [TokenAuthentication]
    permission_classes = [HasLabAPIKeyOrAnalyst]

    def get(self, request, event_id):
        event = get_object_or_404(events_visible_to(request), pk=event_id)
        entries = event.audit_entries.all()
        return Response(SecurityEventAuditSerializer(entries, many=True).data)
