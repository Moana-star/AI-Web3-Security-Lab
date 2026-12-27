"""Deterministic rules for the first security-event workflow.

This is a transparent demo ruleset, not an ML model or a live network sensor.
"""
from dataclasses import dataclass

@dataclass(frozen=True)
class Analysis:
    severity: str
    explanation: str

RULES = {
    "suspicious_payload": Analysis("critical", "A suspicious payload was reported. Preserve the sample and review it in an isolated environment."),
    "repeated_auth_failures": Analysis("high", "Repeated authentication failures may indicate credential guessing. Verify the source and account activity."),
    "privilege_change": Analysis("high", "A privilege change was reported. Confirm that the change was authorized and expected."),
    "unusual_traffic": Analysis("medium", "Unusual traffic was reported. Compare it with the normal baseline before escalating."),
    "policy_violation": Analysis("medium", "A policy violation was reported. Review the related control and supporting evidence."),
    "informational": Analysis("low", "An informational event was recorded. No elevated risk rule matched."),
}

def analyze_event(event_type: str, context: str = "") -> Analysis:
    """Return a stable, explainable classification without contacting a target."""
    result = RULES.get(event_type, RULES["informational"])
    if context.strip():
        return Analysis(result.severity, f"{result.explanation} Analyst context: {context.strip()[:180]}")
    return result
