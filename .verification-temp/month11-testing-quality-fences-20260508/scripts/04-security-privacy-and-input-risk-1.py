from __future__ import annotations

from dataclasses import dataclass


SENSITIVE_WORDS = ("password", "token", "secret")
ALLOWED_ROLES = {"agent", "manager", "auditor"}


@dataclass(frozen=True)
class ExportScenario:
    role: str
    includes_private_notes: bool
    message: str


def can_export_private_notes(role: str) -> bool:
    if role not in ALLOWED_ROLES:
        raise ValueError("unknown role")
    return role == "manager"


def redact_message(message: str) -> str:
    words = message.split()
    safe_words = [
        "[redacted]" if any(marker in word.lower() for marker in SENSITIVE_WORDS) else word
        for word in words
    ]
    return " ".join(safe_words)


def evaluate_export_scenario(scenario: ExportScenario) -> list[str]:
    checks: list[str] = []
    allowed_private_export = can_export_private_notes(scenario.role)

    if scenario.includes_private_notes and not allowed_private_export:
        checks.append("reject private-note export for this role")
    else:
        checks.append("allow export shape check")

    redacted = redact_message(scenario.message)
    if redacted != scenario.message:
        checks.append("assert sensitive words are redacted")
    return checks


def demo() -> None:
    scenario = ExportScenario(
        role="agent",
        includes_private_notes=True,
        message="Fictional note mentions password reset but no real secret.",
    )
    for check in evaluate_export_scenario(scenario):
        print(check)


if __name__ == "__main__":
    demo()