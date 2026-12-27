import sys
from pathlib import Path
from unittest.mock import Mock, patch

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from llm_agent import AgentConfigurationError, explain_security_event


def test_requires_private_groq_key(monkeypatch):
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    with pytest.raises(AgentConfigurationError):
        explain_security_event({"description": "sample"})


def test_uses_groq_and_only_allowlisted_event_fields(monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", "test-only-key")
    monkeypatch.delenv("LLM_BASE_URL", raising=False)
    monkeypatch.delenv("LLM_MODEL", raising=False)
    response = Mock()
    response.json.return_value = {"choices": [{"message": {"content": "Evidence is limited."}}]}
    response.raise_for_status.return_value = None
    with patch("llm_agent.httpx.post", return_value=response) as post:
        result = explain_security_event({
            "event_type": "suspicious_login",
            "severity": "medium",
            "description": "Repeated failures",
            "api_key": "must-not-leak",
        })
    assert result == "Evidence is limited."
    assert post.call_args.args[0] == "https://api.groq.com/openai/v1/chat/completions"
    sent = post.call_args.kwargs["json"]
    assert sent["model"] == "openai/gpt-oss-120b"
    user_message = sent["messages"][1]["content"]
    assert "must-not-leak" not in user_message


def test_rate_limit_is_reported_without_retrying(monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", "test-only-key")
    response = Mock()
    response.status_code = 429
    with patch("llm_agent.httpx.post", return_value=response):
        with pytest.raises(RuntimeError, match="rate limit"):
            explain_security_event({"description": "safe sample"})
