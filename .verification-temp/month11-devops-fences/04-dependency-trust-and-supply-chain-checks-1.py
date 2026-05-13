from __future__ import annotations

import json
import re
import unittest
from dataclasses import dataclass


REQUIREMENT_RE = re.compile(r"^(?P<name>[A-Za-z0-9_.-]+)(?P<specifier>==[A-Za-z0-9_.!+-]+)?(?P<rest>.*)$")


@dataclass(frozen=True)
class DependencyFinding:
    package: str
    severity: str
    message: str


def parse_requirement(line: str) -> tuple[str, str, str] | None:
    cleaned = line.strip()
    if not cleaned or cleaned.startswith("#"):
        return None
    match = REQUIREMENT_RE.match(cleaned)
    if not match:
        return ("<unknown>", "", cleaned)
    return (
        match.group("name").lower().replace("_", "-"),
        match.group("specifier") or "",
        match.group("rest") or "",
    )


def review_requirements(lines: list[str], expected: set[str], require_hashes: bool) -> list[DependencyFinding]:
    findings: list[DependencyFinding] = []
    for line in lines:
        parsed = parse_requirement(line)
        if parsed is None:
            continue
        name, specifier, rest = parsed
        if name not in expected:
            findings.append(DependencyFinding(name, "high", "package is not in the expected allowlist"))
        if not specifier.startswith("=="):
            findings.append(DependencyFinding(name, "medium", "package version is not pinned with =="))
        if require_hashes and "--hash=" not in rest:
            findings.append(DependencyFinding(name, "medium", "hash marker is missing"))
    return findings


def render_dependency_report(findings: list[DependencyFinding]) -> str:
    payload = {
        "finding_count": len(findings),
        "findings": [finding.__dict__ for finding in findings],
    }
    return json.dumps(payload, indent=2, sort_keys=True)


class DependencyTrustTests(unittest.TestCase):
    def test_flags_unknown_and_unpinned_package(self) -> None:
        findings = review_requirements(
            ["requests==2.32.0 --hash=sha256:abc", "helperlib>=1.0"],
            expected={"requests"},
            require_hashes=True,
        )
        messages = [finding.message for finding in findings]
        self.assertIn("package is not in the expected allowlist", messages)
        self.assertIn("package version is not pinned with ==", messages)

    def test_comments_and_blank_lines_are_ignored(self) -> None:
        findings = review_requirements(["# tools", "", "pytest==8.3.0 --hash=sha256:def"], {"pytest"}, True)
        self.assertEqual(findings, [])

    def test_report_is_json(self) -> None:
        report = render_dependency_report([DependencyFinding("demo", "low", "example")])
        self.assertEqual(json.loads(report)["finding_count"], 1)


if __name__ == "__main__":
    unittest.main()