from rest_framework.authtoken.views import ObtainAuthToken
from rest_framework.authtoken.models import Token
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView


class LabTokenView(ObtainAuthToken):
    """Issue a DRF token after Django's configured password authentication."""
    def post(self, request, *args, **kwargs):
        response = super().post(request, *args, **kwargs)
        return response


class CurrentUserView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        roles = list(request.user.groups.filter(
            name__in=("researcher", "analyst", "admin")
        ).values_list("name", flat=True))
        return Response({
            "id": request.user.pk,
            "username": request.user.get_username(),
            "email": request.user.email,
            "roles": roles,
        })


class LogoutView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        Token.objects.filter(user=request.user).delete()
        return Response({"detail": "Token revoked."})
