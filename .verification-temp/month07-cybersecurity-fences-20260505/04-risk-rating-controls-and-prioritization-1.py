from __future__ import annotations

from dataclasses import dataclass


SCORES = {"low": 1, "medium": 2, "high": 3}


@dataclass(frozen=True)
class ThreatFinding:
    finding_id: str
    category: str
    scenario: str
    impact: str
    likelihood: str
    confidence: str
    control: str
    next_step: str


def priority_score(finding: ThreatFinding) -> int:
    try:
        impact = SCORES[finding.impact]
        likelihood = SCORES[finding.likelihood]
        confidence = SCORES[finding.confidence]
    except KeyError as exc:
        raise ValueError(f"unsupported rating: {exc.args[0]}") from exc
    return impact * 3 + likelihood * 2 + confidence


def prioritize_findings(findings: list[ThreatFinding]) -> list[ThreatFinding]:
    return sorted(findings, key=lambda item: (-priority_score(item), item.finding_id))


if __name__ == "__main__":
    findings = [
        ThreatFinding(
            "T1",
            "Information Disclosure",
            "Error responses may reveal whether an account exists.",
            "medium",
            "medium",
            "medium",
            "Generic public error messages",
            "Add regression test for login and reset responses.",
        ),
        ThreatFinding(
            "T2",
            "Elevation of Privilege",
            "A user may request another user's invoice by ID.",
            "high",
            "high",
            "medium",
            "Ownership authorization check",
            "Review route handler and add authorization tests.",
        ),
    ]
    for item in prioritize_findings(findings):
        print(f"{item.finding_id}: score={priority_score(item)} next={item.next_step}")
