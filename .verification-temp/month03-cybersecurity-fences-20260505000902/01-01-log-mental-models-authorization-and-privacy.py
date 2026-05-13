from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class LogFact:
    field: str
    value: str
    sensitivity: str


def classify_auth_log_fields(fields: dict[str, str]) -> list[LogFact]:
    sensitivity_by_field = {
        "timestamp": "low",
        "event": "medium",
        "username": "personal",
        "source_ip": "personal",
        "reason": "medium",
        "token": "secret",
    }
    facts: list[LogFact] = []
    for field, value in sorted(fields.items()):
        sensitivity = sensitivity_by_field.get(field, "unknown")
        facts.append(LogFact(field=field, value=value, sensitivity=sensitivity))
    return facts


def reportable_fields(facts: list[LogFact]) -> dict[str, str]:
    report: dict[str, str] = {}
    for fact in facts:
        if fact.sensitivity == "secret":
            report[fact.field] = "[REDACTED]"
        elif fact.sensitivity == "personal":
            report[fact.field] = "[REVIEW_WITH_NEED_TO_KNOW]"
        else:
            report[fact.field] = fact.value
    return report


sample = {
    "timestamp": "2026-05-05T08:15:00+00:00",
    "event": "login_failed",
    "username": "ana@example.com",
    "source_ip": "203.0.113.42",
    "reason": "bad_password",
    "token": "abc123",
}

facts = classify_auth_log_fields(sample)
print(reportable_fields(facts))
