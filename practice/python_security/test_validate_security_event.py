import pytest

from validate_security_event import validate_security_event


def valid_event():
    return {
        "event_type": "suspicious_login",
        "severity": "HIGH",
        "description": "Repeated failed login attempts from a test address.",
    }


def test_accepts_valid_event_and_normalizes_severity():
    result = validate_security_event(valid_event())

    assert result == {
        "event_type": "suspicious_login",
        "severity": "high",
        "description": "Repeated failed login attempts from a test address.",
    }


def test_rejects_non_dictionary_input():
    with pytest.raises(ValueError, match="dictionary"):
        validate_security_event(["not", "an", "event"])


@pytest.mark.parametrize("field", ["event_type", "severity", "description"])
def test_rejects_missing_required_fields(field):
    event = valid_event()
    del event[field]

    with pytest.raises(ValueError, match=field):
        validate_security_event(event)


@pytest.mark.parametrize("field", ["event_type", "severity", "description"])
@pytest.mark.parametrize("value", ["", "   ", None, 42])
def test_rejects_empty_or_non_string_values(field, value):
    event = valid_event()
    event[field] = value

    with pytest.raises(ValueError, match=field):
        validate_security_event(event)


def test_rejects_unknown_severity():
    event = valid_event()
    event["severity"] = "urgent"

    with pytest.raises(ValueError, match="severity"):
        validate_security_event(event)


def test_accepts_description_at_exact_limit():
    event = valid_event()
    event["description"] = "x" * 2_000

    assert len(validate_security_event(event)["description"]) == 2_000


def test_rejects_description_over_limit():
    event = valid_event()
    event["description"] = "x" * 2_001

    with pytest.raises(ValueError, match="2,000"):
        validate_security_event(event)


def test_discards_unrecognized_client_fields():
    event = valid_event()
    event["is_admin"] = True
    event["internal_score"] = 99

    result = validate_security_event(event)

    assert set(result) == {"event_type", "severity", "description"}
