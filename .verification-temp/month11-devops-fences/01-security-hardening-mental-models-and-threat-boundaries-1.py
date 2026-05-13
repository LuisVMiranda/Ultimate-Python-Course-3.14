from __future__ import annotations

import json
import unittest
from dataclasses import dataclass


@dataclass(frozen=True)
class AutomationSurface:
    name: str
    inputs: tuple[str, ...]
    actions: tuple[str, ...]
    writes_to: tuple[str, ...]
    uses_shell: bool
    reads_secrets: bool
    permission_scope: str


def classify_surface(surface: AutomationSurface) -> dict[str, object]:
    findings: list[str] = []
    controls: list[str] = []

    if surface.reads_secrets:
        findings.append("handles sensitive values")
        controls.extend(["redact logs", "avoid printing environment dumps"])
    if surface.uses_shell:
        findings.append("runs a child process")
        controls.extend(["avoid shell=True", "use argument lists", "set timeouts"])
    if surface.permission_scope in {"admin", "owner", "wildcard"}:
        findings.append("permission scope is too broad")
        controls.append("replace with task-specific role")
    if any(action in {"delete", "restart", "deploy", "write"} for action in surface.actions):
        findings.append("can change operational state")
        controls.extend(["require dry-run", "write audit evidence"])
    if not surface.writes_to:
        controls.append("keep read-only behavior explicit")

    risk = "high" if len(findings) >= 3 else "medium" if findings else "low"
    return {
        "name": surface.name,
        "risk": risk,
        "findings": findings,
        "recommended_controls": sorted(set(controls)),
    }


def render_summary(surfaces: list[AutomationSurface]) -> str:
    reviewed = [classify_surface(surface) for surface in surfaces]
    return json.dumps({"reviewed": reviewed}, indent=2, sort_keys=True)


class HardeningMentalModelTests(unittest.TestCase):
    def test_high_risk_surface_gets_controls(self) -> None:
        surface = AutomationSurface(
            name="deploy-helper",
            inputs=("branch", "environment"),
            actions=("deploy", "restart"),
            writes_to=("release-log",),
            uses_shell=True,
            reads_secrets=True,
            permission_scope="admin",
        )
        result = classify_surface(surface)
        self.assertEqual(result["risk"], "high")
        self.assertIn("avoid shell=True", result["recommended_controls"])
        self.assertIn("require dry-run", result["recommended_controls"])

    def test_read_only_surface_stays_low_risk(self) -> None:
        surface = AutomationSurface(
            name="inventory-report",
            inputs=("region",),
            actions=("read",),
            writes_to=(),
            uses_shell=False,
            reads_secrets=False,
            permission_scope="read-only",
        )
        result = classify_surface(surface)
        self.assertEqual(result["risk"], "low")


if __name__ == "__main__":
    unittest.main()