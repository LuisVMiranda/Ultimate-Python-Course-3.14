from __future__ import annotations

import re
from dataclasses import dataclass


SEVERITY_ORDER = {"low": 1, "medium": 2, "high": 3, "critical": 4}


@dataclass(frozen=True)
class ExposureFinding:
    finding_id: str
    owner: str
    location: str
    kind: str
    severity: str
    evidence: str


def redact_evidence(text: str) -> str:
    rules = [
        (r"(?i)(api[_-]?key\s*=\s*)['\"]?[^'\"\s]+", r"\1[REDACTED]"),
        (r"(?i)(token\s*=\s*)['\"]?[^'\"\s]+", r"\1[REDACTED]"),
        (r"(?i)(password\s*=\s*)['\"]?[^'\"\s]+", r"\1[REDACTED]"),
        (r"(?i)(authorization:\s*bearer\s+)[a-z0-9._-]+", r"\1[REDACTED]"),
    ]
    cleaned = text
    for pattern, replacement in rules:
        cleaned = re.sub(pattern, replacement, cleaned)
    return cleaned


def recommend_action(finding: ExposureFinding) -> str:
    if finding.severity in {"critical", "high"}:
        return "owner review plus rotate or revoke decision before wider sharing"
    if finding.kind in {"password", "private_key", "database_url"}:
        return "owner review and rotation plan"
    return "confirm whether value is live, then document decision"


def build_handoff(findings: list[ExposureFinding]) -> list[dict[str, str]]:
    ordered = sorted(findings, key=lambda item: (-SEVERITY_ORDER[item.severity], item.owner, item.finding_id))
    return [
        {
            "finding_id": item.finding_id,
            "owner": item.owner,
            "location": item.location,
            "kind": item.kind,
            "severity": item.severity,
            "evidence": redact_evidence(item.evidence),
            "next_step": recommend_action(item),
        }
        for item in ordered
    ]


def main() -> None:
    findings = [
        ExposureFinding("SEC-2", "platform", "ci.yml:14", "token", "high", "TOKEN=abc123456789supersecret"),
        ExposureFinding("SEC-1", "app", "settings.env:2", "password", "critical", "PASSWORD=hunter2-but-longer"),
    ]
    for item in build_handoff(findings):
        print(item)


if __name__ == "__main__":
    main()