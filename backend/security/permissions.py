import secrets

from django.conf import settings
from rest_framework.permissions import BasePermission


def _has_key(request):
    if not settings.DEBUG:
        return False
    configured = settings.LAB_API_KEY
    supplied = request.headers.get("X-Lab-API-Key", "")
    return bool(configured and supplied and secrets.compare_digest(supplied, configured))


class HasLabAPIKey(BasePermission):
    """Compatibility permission: valid token with a lab role, or legacy shared key."""
    message = "A valid token with a lab role or legacy X-Lab-API-Key is required."

    def has_permission(self, request, view):
        if request.user and request.user.is_authenticated:
            return request.user.groups.filter(
                name__in=("researcher", "analyst", "admin")
            ).exists()
        return _has_key(request)


class HasLabAPIKeyOrAnalyst(BasePermission):
    """Review and audit-history access is restricted to analysts/admins for user tokens."""
    message = "Analyst or admin role required."

    def has_permission(self, request, view):
        if request.user and request.user.is_authenticated:
            return request.user.groups.filter(name__in=("analyst", "admin")).exists()
        return _has_key(request)
