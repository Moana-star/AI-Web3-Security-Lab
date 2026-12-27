"""Validation helpers for analyst-submitted security events."""

from typing import Any


ALLOWED_SEVERITIES = {"low", "medium", "high", "critical"}
REQUIRED_FIELDS = ("event_type", "severity", "description")
MAX_DESCRIPTION_LENGTH = 2_000


def validate_security_event(event: Any) -> dict[str, str]:
    """Validate and return a clean security event payload.

    The function intentionally returns only allowlisted fields so callers
    cannot accidentally persist arbitrary client-supplied properties.
    """
    if not isinstance(event, dict):
        raise ValueError("Event must be a dictionary.")

    cleaned: dict[str, str] = {}

    for field in REQUIRED_FIELDS:
        value = event.get(field)

        if not isinstance(value, str):
            raise ValueError(f"'{field}' is required and must be a string.")

        value = value.strip()
        if not value:
            raise ValueError(f"'{field}' must not be empty.")

        cleaned[field] = value

    severity = cleaned["severity"].lower()
    if severity not in ALLOWED_SEVERITIES:
        allowed = ", ".join(sorted(ALLOWED_SEVERITIES))
        raise ValueError(f"'severity' must be one of: {allowed}.")

    description = cleaned["description"]
    if len(description) > MAX_DESCRIPTION_LENGTH:
        raise ValueError(
            f"'description' must be at most {MAX_DESCRIPTION_LENGTH:,} characters."
        )

    cleaned["severity"] = severity
    return cleaned
