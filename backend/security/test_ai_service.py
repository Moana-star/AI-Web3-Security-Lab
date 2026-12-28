from types import SimpleNamespace
from unittest.mock import Mock, patch

import httpx
from django.test import SimpleTestCase

from .ai_service import AIConfigurationError, explain_event


class AIServiceTests(SimpleTestCase):
    def setUp(self):
        self.event = SimpleNamespace(
            event_type="repeated_auth_failures",
            severity="high",
            explanation="Repeated failures were reported.",
            context="Synthetic test event.",
            target="private.internal",
            id="sensitive-record-id",
        )

    @patch.dict("os.environ", {"GROQ_API_KEY": ""}, clear=False)
    def test_missing_key_fails_closed(self):
        with self.assertRaises(AIConfigurationError):
            explain_event(self.event)

    @patch.dict("os.environ", {"GROQ_API_KEY": "test-secret"}, clear=False)
    @patch("security.ai_service.httpx.post")
    def test_sends_only_allowlisted_bounded_fields(self, post):
        response = Mock()
        response.json.return_value = {
            "choices": [{"message": {"content": "Defensive explanation."}}]
        }
        post.return_value = response

        result = explain_event(self.event)

        self.assertEqual(result, "Defensive explanation.")
        args, kwargs = post.call_args
        self.assertTrue(args[0].endswith("/chat/completions"))
        self.assertEqual(kwargs["headers"]["Authorization"], "Bearer test-secret")
        messages = kwargs["json"]["messages"]
        self.assertIn("untrusted data", messages[0]["content"])
        user_content = messages[1]["content"]
        self.assertIn("repeated_auth_failures", user_content)
        self.assertNotIn("private.internal", user_content)
        self.assertNotIn("sensitive-record-id", user_content)
        self.assertLessEqual(len(user_content), 2000)

    @patch.dict("os.environ", {"GROQ_API_KEY": "test-secret"}, clear=False)
    @patch("security.ai_service.httpx.post")
    def test_provider_rate_limit_has_safe_message(self, post):
        request = httpx.Request("POST", "https://api.groq.com/openai/v1/chat/completions")
        response = httpx.Response(429, request=request)
        post.side_effect = httpx.HTTPStatusError(
            "rate limited", request=request, response=response
        )
        with self.assertRaisesRegex(RuntimeError, "rate limit"):
            explain_event(self.event)

    @patch.dict("os.environ", {"GROQ_API_KEY": "test-secret"}, clear=False)
    @patch("security.ai_service.httpx.post")
    def test_network_timeout_is_safely_reported(self, post):
        post.side_effect = httpx.TimeoutException("simulated timeout")
        with self.assertRaisesRegex(RuntimeError, "failed safely"):
            explain_event(self.event)

    @patch.dict("os.environ", {"GROQ_API_KEY": "test-secret"}, clear=False)
    @patch("security.ai_service.httpx.post")
    def test_malformed_or_empty_provider_response_is_rejected(self, post):
        response = Mock()
        response.json.return_value = {"choices": [{"message": {"content": "  "}}]}
        post.return_value = response
        with self.assertRaisesRegex(RuntimeError, "failed safely"):
            explain_event(self.event)
