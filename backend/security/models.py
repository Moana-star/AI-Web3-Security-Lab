import uuid

from django.conf import settings
from django.db import models


class SecurityEvent(models.Model):
    class Severity(models.TextChoices):
        LOW = "low", "Low"
        MEDIUM = "medium", "Medium"
        HIGH = "high", "High"
        CRITICAL = "critical", "Critical"

    class Status(models.TextChoices):
        OPEN = "open", "Open"
        REVIEWED = "reviewed", "Reviewed"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="security_events",
    )
    target = models.CharField(max_length=253)
    event_type = models.CharField(max_length=48)
    context = models.TextField(blank=True, max_length=1000)
    severity = models.CharField(max_length=12, choices=Severity.choices)
    explanation = models.CharField(max_length=500)
    status = models.CharField(max_length=12, choices=Status.choices, default=Status.OPEN)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["severity", "created_at"], name="security_severity_created_idx"),
            models.Index(fields=["owner", "created_at"], name="security_owner_created_idx"),
        ]

    def __str__(self):
        return f"{self.event_type} on {self.target} ({self.severity})"


class SecurityEventAudit(models.Model):
    """Append-only status-change record with the authenticated actor where available."""

    event = models.ForeignKey(
        SecurityEvent,
        on_delete=models.PROTECT,
        related_name="audit_entries",
    )
    previous_status = models.CharField(max_length=12, choices=SecurityEvent.Status.choices)
    new_status = models.CharField(max_length=12, choices=SecurityEvent.Status.choices)
    note = models.CharField(max_length=1000, blank=True)
    actor = models.CharField(max_length=40, default="shared_api_key")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at"]
        indexes = [
            models.Index(fields=["event", "created_at"], name="event_audit_timeline_idx")
        ]

    def __str__(self):
        return f"{self.event_id}: {self.previous_status} -> {self.new_status}"
