from unittest.mock import patch

from django.contrib.auth.models import Group, User
from rest_framework.authtoken.models import Token
from rest_framework.test import APITestCase

from .models import SecurityEvent


class TokenAuthenticationAndAITests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="analyst", password="Safe-demo-pass-2026!")
        group, _ = Group.objects.get_or_create(name="analyst")
        self.user.groups.add(group)
        self.token = Token.objects.create(user=self.user)
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {self.token.key}")
        self.event = SecurityEvent.objects.create(
            target="demo.example.test",
            event_type="repeated_auth_failures",
            context="Synthetic repeated login failures.",
            severity="high",
            explanation="Repeated authentication failures were reported.",
        )

    def test_current_user_returns_assigned_role(self):
        response = self.client.get("/api/v1/auth/me/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["roles"], ["analyst"])

    def test_logout_revokes_token(self):
        response = self.client.post("/api/v1/auth/logout/")
        self.assertEqual(response.status_code, 200)
        self.assertFalse(Token.objects.filter(user=self.user).exists())

    @patch("security.ai_views.explain_event", return_value="Synthetic triage explanation.")
    def test_analyst_can_request_bounded_ai_explanation(self, explain):
        response = self.client.post(
            f"/api/v1/events/{self.event.pk}/ai-analysis/", {}, format="json"
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["analysis"], "Synthetic triage explanation.")
        self.assertTrue(response.data["human_review_required"])
        explain.assert_called_once_with(self.event)

    def test_unauthenticated_ai_request_is_rejected(self):
        self.client.credentials()
        response = self.client.post(
            f"/api/v1/events/{self.event.pk}/ai-analysis/", {}, format="json"
        )
        self.assertEqual(response.status_code, 401)

    def test_researcher_cannot_request_ai_analysis(self):
        researcher = Group.objects.create(name="researcher")
        user = User.objects.create_user(username="researcher", password="Safe-demo-pass-2026!")
        user.groups.add(researcher)
        token = Token.objects.create(user=user)
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {token.key}")
        response = self.client.post(
            f"/api/v1/events/{self.event.pk}/ai-analysis/", {}, format="json"
        )
        self.assertEqual(response.status_code, 403)
