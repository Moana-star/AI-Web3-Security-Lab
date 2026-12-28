from rest_framework.authtoken.models import Token
from rest_framework.authtoken.views import ObtainAuthToken
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.throttling import AnonRateThrottle
from rest_framework.response import Response
from rest_framework.views import APIView


class LabTokenView(ObtainAuthToken):
    """Issue a DRF token with anonymous login throttling enabled."""
    permission_classes = [AllowAny]
    throttle_classes = [AnonRateThrottle]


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
