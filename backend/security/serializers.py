import re
from rest_framework import serializers
from .models import SecurityEvent

TARGET_PATTERN = re.compile(r"^[A-Za-z0-9](?:[A-Za-z0-9.-]{0,251}[A-Za-z0-9])?$")

class SecurityEventCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = SecurityEvent
        fields = ["target", "event_type", "context"]

    def validate_target(self, value):
        value = value.strip()
        if not TARGET_PATTERN.fullmatch(value) or ".." in value:
            raise serializers.ValidationError("Use a hostname or asset identifier without a URL, path, or whitespace.")
        return value.lower()

    def validate_event_type(self, value):
        allowed = {choice for choice, _label in [
            ("suspicious_payload", "Suspicious payload"),
            ("repeated_auth_failures", "Repeated authentication failures"),
            ("privilege_change", "Privilege change"),
            ("unusual_traffic", "Unusual traffic"),
            ("policy_violation", "Policy violation"),
            ("informational", "Informational"),
        ]}
        if value not in allowed:
            raise serializers.ValidationError("Select a supported event type.")
        return value

class SecurityEventSerializer(serializers.ModelSerializer):
    class Meta:
        model = SecurityEvent
        fields = ["id", "target", "event_type", "context", "severity", "explanation", "status", "created_at"]
        read_only_fields = fields
