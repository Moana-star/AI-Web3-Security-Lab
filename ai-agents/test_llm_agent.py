import os
import sys
from pathlib import Path
from unittest.mock import Mock, patch

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from llm_agent import AgentConfigurationError, explain_security_event


def test_requires_private_configuration(monkeypatch):
    monkeypatch.delenv("LLM_API_KEY", raising=False)
    monkeypatch.delenv("LLM_MODEL", raising=False)
    with pytest.raises(AgentConfigurationError):
        explain_security_event({"description": "sample"})


def test_sends_only_allowlisted_event_fields(monkeypatch):
    monkeypatch.setenv("LLM_API_KEY", "test-only-key")
    monkeypatch.setenv("LLM_MODEL", "test-model")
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
    sent = post.call_args.kwargs["json"]["messages"][1]["content"]
    assert "must-not-leak" not in sent
