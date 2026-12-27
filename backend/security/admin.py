from django.contrib import admin
from .models import SecurityEvent

@admin.register(SecurityEvent)
class SecurityEventAdmin(admin.ModelAdmin):
    list_display = ("created_at", "target", "event_type", "severity", "status")
    list_filter = ("severity", "status", "event_type")
    search_fields = ("target", "context", "explanation")
    readonly_fields = ("id", "created_at", "severity", "explanation")
