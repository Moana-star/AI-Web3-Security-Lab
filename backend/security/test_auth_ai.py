from unittest.mock import patch

from django.contrib.auth.models import Group, User
from django.core.cache import cache
from django.test import override_settings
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
            owner=self.user,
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
    def test_analyst_can_request_owned_event_ai_explanation(self, explain):
        response = self.client.post(
            f"/api/v1/events/{self.event.pk}/ai-analysis/", {}, format="json"
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["analysis"], "Synthetic triage explanation.")
        self.assertTrue(response.data["human_review_required"])
        explain.assert_called_once_with(self.event)

    def test_analyst_can_create_event_and_is_recorded_as_reviewer(self):
        response = self.client.post("/api/v1/events/", {
            "target": "new.example.test",
            "event_type": "informational",
            "context": "Synthetic analyst-created report.",
        }, format="json")
        self.assertEqual(response.status_code, 201)
        event_id = response.data["id"]
        created = SecurityEvent.objects.get(pk=event_id)
        self.assertEqual(created.owner, self.user)
        reviewed = self.client.post(
            f"/api/v1/events/{event_id}/review/",
            {"status": "reviewed", "note": "Reviewed by authenticated analyst."},
            format="json",
        )
        self.assertEqual(reviewed.status_code, 200)
        self.assertEqual(reviewed.data["audit"]["actor"], "analyst")

    def test_researcher_can_submit_but_cannot_review_events(self):
        researcher, _ = Group.objects.get_or_create(name="researcher")
        user = User.objects.create_user(username="reader", password="Safe-demo-pass-2026!")
        user.groups.add(researcher)
        token = Token.objects.create(user=user)
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {token.key}")
        created = self.client.post("/api/v1/events/", {
            "target": "reader.example.test",
            "event_type": "informational",
            "context": "Synthetic report.",
        }, format="json")
        self.assertEqual(created.status_code, 201)
        denied = self.client.post(
            f"/api/v1/events/{created.data['id']}/review/",
            {"status": "reviewed"}, format="json",
        )
        self.assertEqual(denied.status_code, 403)

    def test_user_cannot_read_or_analyze_another_users_event(self):
        other = User.objects.create_user(username="other-analyst", password="Safe-demo-pass-2026!")
        group = Group.objects.get(name="analyst")
        other.groups.add(group)
        other_token = Token.objects.create(user=other)
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {other_token.key}")

        self.assertEqual(self.client.get("/api/v1/events/").data, [])
        self.assertEqual(
            self.client.post(f"/api/v1/events/{self.event.pk}/ai-analysis/", {}, format="json").status_code,
            404,
        )
        self.assertEqual(
            self.client.post(
                f"/api/v1/events/{self.event.pk}/review/",
                {"status": "reviewed"}, format="json",
            ).status_code,
            404,
        )
        self.assertEqual(
            self.client.get(f"/api/v1/events/{self.event.pk}/history/").status_code,
            404,
        )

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
        self.event.owner = user
        self.event.save(update_fields=["owner"])
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {token.key}")
        response = self.client.post(
            f"/api/v1/events/{self.event.pk}/ai-analysis/", {}, format="json"
        )
        self.assertEqual(response.status_code, 403)

    @override_settings(REST_FRAMEWORK={"DEFAULT_THROTTLE_RATES": {"anon": "1/min"}})
    def test_login_endpoint_throttles_anonymous_attempts(self):
        cache.clear()
        self.client.credentials()
        first = self.client.post("/api/v1/auth/token/", {
            "username": "not-a-user", "password": "wrong"
        }, format="json")
        second = self.client.post("/api/v1/auth/token/", {
            "username": "not-a-user", "password": "wrong"
        }, format="json")
        self.assertEqual(first.status_code, 400)
        self.assertEqual(second.status_code, 429)
