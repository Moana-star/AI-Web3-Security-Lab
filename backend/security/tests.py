from django.test import override_settings
from rest_framework.test import APITestCase
from .models import SecurityEvent

@override_settings(LAB_API_KEY="test-lab-key")
class SecurityEventAPITests(APITestCase):
    def setUp(self):
        self.headers = {"HTTP_X_LAB_API_KEY": "test-lab-key"}
        self.url = "/api/v1/events/"

    def test_health_is_public(self):
        response = self.client.get("/api/health/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["status"], "ok")

    def test_event_endpoint_rejects_missing_key(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 403)

    def test_create_event_classifies_and_persists(self):
        response = self.client.post(self.url, {
            "target": "api.example.test",
            "event_type": "repeated_auth_failures",
            "context": "Multiple rejected sign-in attempts were reported.",
        }, format="json", **self.headers)
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data["severity"], "high")
        self.assertIn("Repeated authentication failures", response.data["explanation"])
        self.assertEqual(SecurityEvent.objects.count(), 1)

    def test_target_rejects_urls_and_paths(self):
        response = self.client.post(self.url, {
            "target": "https://example.test/login",
            "event_type": "informational",
        }, format="json", **self.headers)
        self.assertEqual(response.status_code, 400)
        self.assertEqual(SecurityEvent.objects.count(), 0)

    def test_event_list_returns_persisted_records(self):
        self.client.post(self.url, {
            "target": "mail.example.test",
            "event_type": "suspicious_payload",
        }, format="json", **self.headers)
        response = self.client.get(self.url, **self.headers)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)
