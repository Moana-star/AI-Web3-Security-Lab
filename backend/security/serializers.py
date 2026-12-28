import re

from rest_framework import serializers

from .models import SecurityEvent, SecurityEventAudit

TARGET_PATTERN = re.compile(r"^[A-Za-z0-9](?:[A-Za-z0-9.-]{0,251}[A-Za-z0-9])?$")
EVENT_TYPES = {
    "suspicious_payload",
    "repeated_auth_failures",
    "privilege_change",
    "unusual_traffic",
    "policy_violation",
    "informational",
}


class SecurityEventCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = SecurityEvent
        fields = ["target", "event_type", "context"]

    def validate_target(self, value):
        value = value.strip()
        if not TARGET_PATTERN.fullmatch(value) or ".." in value:
            raise serializers.ValidationError(
                "Use a hostname or asset identifier without a URL, path, or whitespace."
            )
        return value.lower()

    def validate_event_type(self, value):
        if value not in EVENT_TYPES:
            raise serializers.ValidationError("Select a supported event type.")
        return value


class SecurityEventSerializer(serializers.ModelSerializer):
    class Meta:
        model = SecurityEvent
        fields = [
            "id", "target", "event_type", "context", "severity",
            "explanation", "status", "created_at",
        ]
        read_only_fields = fields


class SecurityEventReviewSerializer(serializers.Serializer):
    status = serializers.ChoiceField(choices=SecurityEvent.Status.choices)
    note = serializers.CharField(required=False, allow_blank=True, max_length=1000)


class SecurityEventAuditSerializer(serializers.ModelSerializer):
    class Meta:
        model = SecurityEventAudit
        fields = [
            "id", "previous_status", "new_status", "note", "actor", "created_at"
        ]
        read_only_fields = fields
