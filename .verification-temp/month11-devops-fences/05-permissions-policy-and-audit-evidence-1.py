from __future__ import annotations

import json
import unittest
from dataclasses import dataclass


@dataclass(frozen=True)
class PolicyStatement:
    principal: str
    actions: tuple[str, ...]
    resources: tuple[str, ...]


@dataclass(frozen=True)
class PermissionFinding:
    principal: str
    severity: str
    message: str


def mask_principal(principal: str) -> str:
    if "@" not in principal:
        return principal[:3] + "...<masked>"
    name, domain = principal.split("@", 1)
    return f"{name[:2]}...<masked>@{domain}"


def review_policy(statement: PolicyStatement, required_actions: set[str]) -> list[PermissionFinding]:
    findings: list[PermissionFinding] = []
    action_set = set(statement.actions)
    if "*" in action_set:
        findings.append(PermissionFinding(statement.principal, "high", "wildcard action is too broad"))
    extra_actions = sorted(action_set - required_actions - {"*"})
    if extra_actions:
        findings.append(
            PermissionFinding(
                statement.principal,
                "medium",
                "unused actions: " + ", ".join(extra_actions),
            )
        )
    missing_actions = sorted(required_actions - action_set)
    if missing_actions and "*" not in action_set:
        findings.append(
            PermissionFinding(
                statement.principal,
                "low",
                "required actions missing: " + ", ".join(missing_actions),
            )
        )
    if any(resource == "*" for resource in statement.resources):
        findings.append(PermissionFinding(statement.principal, "medium", "resource wildcard needs review"))
    return findings


def render_audit_evidence(statement: PolicyStatement, findings: list[PermissionFinding]) -> str:
    payload = {
        "principal": mask_principal(statement.principal),
        "action_count": len(statement.actions),
        "resource_count": len(statement.resources),
        "findings": [
            {"severity": finding.severity, "message": finding.message}
            for finding in findings
        ],
    }
    return json.dumps(payload, indent=2, sort_keys=True)


class PermissionPolicyTests(unittest.TestCase):
    def test_wildcard_action_is_high_severity(self) -> None:
        statement = PolicyStatement("deploy-bot@example.com", ("*",), ("project:checkout",))
        findings = review_policy(statement, {"service.read"})
        self.assertEqual(findings[0].severity, "high")

    def test_unused_actions_are_reported(self) -> None:
        statement = PolicyStatement("ci-bot@example.com", ("service.read", "service.delete"), ("project:checkout",))
        findings = review_policy(statement, {"service.read"})
        self.assertIn("service.delete", findings[0].message)

    def test_audit_evidence_masks_principal_name(self) -> None:
        statement = PolicyStatement("deploy-bot@example.com", ("service.read",), ("project:checkout",))
        report = render_audit_evidence(statement, [])
        self.assertNotIn("deploy-bot@example.com", report)
        self.assertIn("@example.com", report)


if __name__ == "__main__":
    unittest.main()