import secrets
from django.conf import settings
from rest_framework.permissions import BasePermission

class HasLabAPIKey(BasePermission):
    message = "A valid X-Lab-API-Key header is required."

    def has_permission(self, request, view):
        configured = settings.LAB_API_KEY
        supplied = request.headers.get("X-Lab-API-Key", "")
        return bool(configured and supplied and secrets.compare_digest(supplied, configured))
