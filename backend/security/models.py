import uuid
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
    target = models.CharField(max_length=253)
    event_type = models.CharField(max_length=48)
    context = models.TextField(blank=True, max_length=1000)
    severity = models.CharField(max_length=12, choices=Severity.choices)
    explanation = models.CharField(max_length=500)
    status = models.CharField(max_length=12, choices=Status.choices, default=Status.OPEN)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [models.Index(fields=["severity", "created_at"])]

    def __str__(self):
        return f"{self.event_type} on {self.target} ({self.severity})"
