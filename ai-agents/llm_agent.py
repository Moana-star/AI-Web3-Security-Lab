"""Optional OpenAI-compatible model adapter with a deliberately narrow tool surface.

This agent can explain a supplied security event. It cannot scan hosts, execute shell
commands, sign transactions, move funds, or change infrastructure.
"""
from __future__ import annotations

import os
from typing import Any

import httpx


class AgentConfigurationError(RuntimeError):
    pass


def explain_security_event(event: dict[str, Any]) -> str:
    api_key = os.getenv("LLM_API_KEY", "").strip()
    base_url = os.getenv("LLM_BASE_URL", "https://api.openai.com/v1").rstrip("/")
    model = os.getenv("LLM_MODEL", "").strip()
    if not api_key or not model:
        raise AgentConfigurationError(
            "Set LLM_API_KEY and LLM_MODEL in your local environment to enable the model."
        )

    # Send only the explicit event fields; never pass credentials or environment data.
    safe_event = {
        "event_type": str(event.get("event_type", ""))[:80],
        "severity": str(event.get("severity", ""))[:30],
        "description": str(event.get("description", ""))[:2000],
    }
    payload = {
        "model": model,
        "temperature": 0,
        "messages": [
            {
                "role": "system",
                "content": (
                    "You are a cautious security triage assistant. Explain the supplied "
                    "event, distinguish evidence from hypotheses, and recommend defensive "
                    "verification steps. Do not claim to have performed actions. Never "
                    "request secrets or recommend attacking a third-party system."
                ),
            },
            {"role": "user", "content": f"Analyze this supplied event: {safe_event!r}"},
        ],
    }
    try:
        response = httpx.post(
            f"{base_url}/chat/completions",
            headers={"Authorization": f"Bearer {api_key}"},
            json=payload,
            timeout=httpx.Timeout(20.0, connect=5.0),
        )
        response.raise_for_status()
        body = response.json()
        answer = body["choices"][0]["message"]["content"]
        if not isinstance(answer, str) or not answer.strip():
            raise ValueError("The model returned an empty response.")
        return answer.strip()
    except (httpx.HTTPError, KeyError, IndexError, TypeError, ValueError) as exc:
        raise RuntimeError("The AI analysis request failed safely; no action was taken.") from exc
