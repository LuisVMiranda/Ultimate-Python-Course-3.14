# Dependency Trust and Supply-Chain Checks

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain dependency trust in everyday language.
- Review a simple dependency list for unpinned or unexpected packages.
- Separate local policy checks from full vulnerability scanning.
- Produce a small supply-chain findings report.

## 🧠 Layman Explanation

A dependency is code your project invites into the building. Most dependencies are useful, but you still want to know who you invited, which version they are, and whether the invitation is too vague.

Supply-chain hardening asks: where did this code come from, is the version pinned, is it expected, and can we rebuild the same environment later?

> Key mental model: dependencies are teammates you did not write; treat them with the same review discipline as your own code.

## 🌍 Why This Matters

DevOps tools often run in privileged places: CI jobs, release scripts, cloud automation, and incident workstations. A surprising or floating dependency can change behavior between runs.

This lesson does not replace professional vulnerability databases or package signing workflows. It teaches a beginner-friendly local policy check: expected names, pinned versions, and optional hashes.

## 📚 Concept Walkthrough

| Check | Why It Matters | Example Finding |
|---|---|---|
| Expected package | Blocks surprise additions | `unknown package: helperlib` |
| Pinned version | Supports repeatable installs | `requests` without `==` |
| Hash marker | Detects package artifact drift | missing `--hash=...` marker |
| Comment handling | Avoids false positives | ignore blank and comment lines |
| Report contract | Makes review repeatable | JSON finding list |

## 💻 Code Example

```python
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
```

Real teams use dedicated tools for vulnerability scanning, lockfiles, package indexes, signatures, and CI enforcement. This local check is still valuable because it catches simple drift before more expensive tooling runs.

## ⚠️ Common Mistakes

- Treating "latest" as automatically safer.
- Installing from a dependency list nobody reviews.
- Confusing a pinned version with proof that a package is safe.
- Running CI with broad secrets available during dependency installation.
- Letting generated reports hide which package caused which finding.

## 💡 Reminder

Supply-chain hardening is layered: expected packages, pinned versions, lockfiles, hashes, vulnerability checks, and restricted CI permissions work together.

## 🧼 Clean-Code Lens

- Keep parsing small and predictable.
- Use structured findings with severity and package names.
- Avoid network calls in beginner policy checks.
- Make allowlists explicit.
- Keep reports deterministic for tests and reviews.

## 🧪 Practice Tasks

1. Add a finding for direct URL requirements.
2. Add a finding for editable installs such as `-e .`.
3. Add package owner notes to the report.
4. Add a summary grouped by severity.
5. Add tests for mixed-case package names.

## ✅ Knowledge Check

1. Why are unpinned dependencies risky for repeatable automation?
2. What does an allowlist check catch?
3. Why is this local check not the same as a vulnerability scanner?
4. What does the `--hash=` marker represent in the lesson?
5. Why should dependency findings name the package directly?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: repeatability, surprise package, local policy vs vulnerability database
  CONSIDER: artifact integrity marker, named finding, review evidence
  WATCH: pinned does not mean safe by itself
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: venv](https://docs.python.org/3.14/library/venv.html)
- [Python Packaging User Guide: Dependency specifiers](https://packaging.python.org/en/latest/specifications/dependency-specifiers/)
- [Python Packaging User Guide: Secure installs](https://pip.pypa.io/en/stable/topics/secure-installs/)

## 🧭 Takeaways

- Dependency trust starts with knowing what is expected.
- Pinned versions support repeatability but do not replace review.
- Local policy checks can catch drift before CI or release time.
