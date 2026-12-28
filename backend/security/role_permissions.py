from rest_framework.permissions import BasePermission

ROLE_GROUPS = {"researcher", "analyst", "admin"}


class HasLabRole(BasePermission):
    """Require an authenticated user assigned to one of the allowed Django groups."""
    allowed_roles = ()

    def has_permission(self, request, view):
        user = request.user
        return bool(
            user and user.is_authenticated
            and user.groups.filter(name__in=self.allowed_roles).exists()
        )


class IsResearcherOrAbove(HasLabRole):
    allowed_roles = ("researcher", "analyst", "admin")


class IsAnalystOrAdmin(HasLabRole):
    allowed_roles = ("analyst", "admin")


class IsLabAdmin(HasLabRole):
    allowed_roles = ("admin",)
