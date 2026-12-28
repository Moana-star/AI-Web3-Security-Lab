from django.test import override_settings
from rest_framework.test import APITestCase

from .models import SecurityEvent, SecurityEventAudit


@override_settings(LAB_API_KEY="test-lab-key", DEBUG=True)
class SecurityEventAPITests(APITestCase):
    def setUp(self):
        self.headers = {"HTTP_X_LAB_API_KEY": "test-lab-key"}
        self.url = "/api/v1/events/"

    def create_event(self):
        response = self.client.post(
            self.url,
            {
                "target": "api.example.test",
                "event_type": "repeated_auth_failures",
                "context": "Multiple rejected sign-in attempts were reported.",
            },
            format="json",
            **self.headers,
        )
        self.assertEqual(response.status_code, 201)
        return response.data

    def test_health_is_public(self):
        response = self.client.get("/api/health/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["status"], "ok")

    def test_event_endpoint_rejects_missing_key(self):
        self.assertEqual(self.client.get(self.url).status_code, 401)

    def test_create_event_classifies_and_persists(self):
        response = self.client.post(
            self.url,
            {
                "target": "api.example.test",
                "event_type": "repeated_auth_failures",
                "context": "Multiple rejected sign-in attempts were reported.",
            },
            format="json",
            **self.headers,
        )
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data["severity"], "high")
        self.assertIn("Repeated authentication failures", response.data["explanation"])
        self.assertEqual(SecurityEvent.objects.count(), 1)

    def test_target_rejects_urls_and_paths(self):
        response = self.client.post(
            self.url,
            {"target": "https://example.test/login", "event_type": "informational"},
            format="json",
            **self.headers,
        )
        self.assertEqual(response.status_code, 400)
        self.assertEqual(SecurityEvent.objects.count(), 0)

    def test_event_list_returns_persisted_records(self):
        self.create_event()
        response = self.client.get(self.url, **self.headers)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)

    def test_review_transition_creates_audit_record(self):
        event = self.create_event()
        response = self.client.post(
            f"{self.url}{event['id']}/review/",
            {"status": "reviewed", "note": "Checked synthetic evidence."},
            format="json",
            **self.headers,
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["event"]["status"], "reviewed")
        self.assertEqual(response.data["audit"]["previous_status"], "open")
        self.assertEqual(response.data["audit"]["new_status"], "reviewed")
        self.assertEqual(response.data["audit"]["actor"], "shared_api_key")
        self.assertEqual(SecurityEventAudit.objects.count(), 1)

    def test_event_history_is_available_to_key_holder(self):
        event = self.create_event()
        self.client.post(
            f"{self.url}{event['id']}/review/",
            {"status": "reviewed"},
            format="json",
            **self.headers,
        )
        response = self.client.get(
            f"{self.url}{event['id']}/history/",
            **self.headers,
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)

    def test_review_endpoint_rejects_missing_key(self):
        event = self.create_event()
        response = self.client.post(
            f"{self.url}{event['id']}/review/",
            {"status": "reviewed"},
            format="json",
        )
        self.assertEqual(response.status_code, 401)

    def test_review_rejects_invalid_status(self):
        event = self.create_event()
        response = self.client.post(
            f"{self.url}{event['id']}/review/",
            {"status": "closed"},
            format="json",
            **self.headers,
        )
        self.assertEqual(response.status_code, 400)
        self.assertEqual(SecurityEventAudit.objects.count(), 0)

    def test_repeating_same_status_does_not_create_duplicate_audit(self):
        event = self.create_event()
        review_url = f"{self.url}{event['id']}/review/"
        for _ in range(2):
            response = self.client.post(
                review_url,
                {"status": "reviewed"},
                format="json",
                **self.headers,
            )
            self.assertEqual(response.status_code, 200)
        self.assertEqual(SecurityEventAudit.objects.count(), 1)
