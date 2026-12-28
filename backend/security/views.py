from django.db import transaction
from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from .analyzer import analyze_event
from .models import SecurityEvent, SecurityEventAudit
from .permissions import HasLabAPIKey
from .serializers import (
    SecurityEventAuditSerializer,
    SecurityEventCreateSerializer,
    SecurityEventReviewSerializer,
    SecurityEventSerializer,
)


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
        event = serializer.save(
            severity=analysis.severity,
            explanation=analysis.explanation,
        )
        return Response(
            SecurityEventSerializer(event).data,
            status=status.HTTP_201_CREATED,
        )


class SecurityEventReviewView(APIView):
    """Record a review-state transition and its audit entry atomically."""

    authentication_classes = []
    permission_classes = [HasLabAPIKey]

    def post(self, request, event_id):
        serializer = SecurityEventReviewSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        new_status = serializer.validated_data["status"]
        note = serializer.validated_data.get("note", "").strip()

        with transaction.atomic():
            # Lock the row so concurrent review requests cannot record a stale transition.
            event = get_object_or_404(
                SecurityEvent.objects.select_for_update(),
                pk=event_id,
            )
            if new_status == event.status:
                return Response(
                    {
                        "detail": f"Event is already {new_status}.",
                        "event": SecurityEventSerializer(event).data,
                    },
                    status=status.HTTP_200_OK,
                )

            previous_status = event.status
            event.status = new_status
            event.save(update_fields=["status"])
            audit = SecurityEventAudit.objects.create(
                event=event,
                previous_status=previous_status,
                new_status=new_status,
                note=note,
                # This is deliberately not presented as an individual identity.
                actor="shared_api_key",
            )

        return Response(
            {
                "event": SecurityEventSerializer(event).data,
                "audit": SecurityEventAuditSerializer(audit).data,
            },
            status=status.HTTP_200_OK,
        )

class SecurityEventHistoryView(APIView):
    authentication_classes = []
    permission_classes = [HasLabAPIKey]

    def get(self, request, event_id):
        event = get_object_or_404(SecurityEvent, pk=event_id)
        entries = event.audit_entries.all()
        return Response(SecurityEventAuditSerializer(entries, many=True).data)
