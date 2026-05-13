from __future__ import annotations

import unittest
from dataclasses import dataclass


SEVERITY_RULES = {
    "sev1": "critical user impact or active security risk",
    "sev2": "major feature unavailable for many users",
    "sev3": "limited user impact or degraded internal workflow",
    "sev4": "minor issue, follow-up, or low-risk investigation",
}


@dataclass(frozen=True)
class IncidentIntake:
    incident_id: str
    severity: str
    service: str
    reporter: str
    summary: str


def validate_incident_intake(intake: IncidentIntake) -> list[str]:
    errors: list[str] = []
    if not intake.incident_id.startswith("INC-"):
        errors.append("incident_id must start with INC-")
    if intake.severity not in SEVERITY_RULES:
        errors.append("severity must be sev1, sev2, sev3, or sev4")
    if not intake.service.replace("-", "").isalnum():
        errors.append("service must use letters, numbers, and hyphens")
    if "@" not in intake.reporter:
        errors.append("reporter must identify a reachable contact")
    if len(intake.summary.strip()) < 12:
        errors.append("summary must describe observable impact")
    return errors


def build_response_frame(intake: IncidentIntake) -> dict[str, str]:
    errors = validate_incident_intake(intake)
    if errors:
        return {"status": "blocked", "next_step": "; ".join(errors)}
    return {
        "status": "ready",
        "severity_meaning": SEVERITY_RULES[intake.severity],
        "next_step": "collect bounded evidence before proposing a fix",
    }


class IncidentIntakeTests(unittest.TestCase):
    def test_valid_intake_builds_ready_frame(self) -> None:
        intake = IncidentIntake(
            incident_id="INC-2026-0504",
            severity="sev2",
            service="checkout-api",
            reporter="ops@example.com",
            summary="Checkout requests return elevated errors",
        )
        frame = build_response_frame(intake)
        self.assertEqual(frame["status"], "ready")
        self.assertIn("bounded evidence", frame["next_step"])

    def test_invalid_intake_blocks_collection(self) -> None:
        intake = IncidentIntake(
            incident_id="ticket-1",
            severity="urgent",
            service="checkout_api",
            reporter="ops",
            summary="bad",
        )
        frame = build_response_frame(intake)
        self.assertEqual(frame["status"], "blocked")
        self.assertIn("severity", frame["next_step"])


if __name__ == "__main__":
    unittest.main()
