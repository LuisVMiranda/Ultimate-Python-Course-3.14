# 06 - Defensive Test Suite Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Build a defensive test-suite runner for local lab fixtures.
- Validate authorization and output boundaries before writing reports.
- Run harmless checks for validation, redaction, and access-control controls.
- Produce safe JSON and Markdown reports.
- Test the suite's own guardrails with `unittest`.

## 🧠 Layman Explanation

This capstone is a safety inspector for a training lab. It reads the lab plan, checks that the work is approved, runs local tests against fictional examples, and writes a report that a teammate can review.

It does not attack a website. It does not guess passwords. It does not scan the network. It proves that defensive controls still behave as expected.

> Mental model: the suite tests guardrails in a sandbox, then reports the facts without leaking sensitive text.

## 🌍 Why This Matters

Professional security testing is valuable when it is repeatable, authorized, and connected to remediation. A defensive test suite can protect input validation, redaction, and access-control rules across future releases. It also gives learners portfolio evidence that they understand security boundaries, testing discipline, and safe reporting.

This capstone combines the Cybersecurity, Testing and Quality, Performance and Concurrency, and Proofreading lenses: bounded local fixtures, deterministic checks, safe failure output, and readable reports.

## 📚 Concept Walkthrough

| Component | Responsibility | Guardrail |
|---|---|---|
| Lab plan | Describes approval and categories | Reject vague or live-system scope |
| Checks | Run local defensive assertions | No network or shell activity |
| Findings | Capture failed security promises | Redact evidence |
| Reporter | Write JSON and Markdown | Keep output inside approved root |
| Tests | Verify the suite itself | Use deterministic fixtures |

## 💻 Code Example

```python
from __future__ import annotations

import argparse
import json
import re
import sys
import unittest
from dataclasses import asdict, dataclass
from pathlib import Path


ALLOWED_CATEGORIES = {"input-validation", "redaction", "access-control"}
ALLOWED_TARGET_TYPES = {"local-fixture", "local-function", "training-app"}
BLOCKED_SCOPE_WORDS = {"production", "internet", "real-user", "credential-guessing", "denial-of-service"}
USERNAME_RE = re.compile(r"^[a-z][a-z0-9_-]{2,31}$")
SECRET_RE = re.compile(r"(?i)(token|password|api[_-]?key)\s*[:=]\s*([^\s,;]+)")
EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")


def workspace_temp_base() -> Path:
    base = Path.cwd() / ".verification-temp" / "month11-defensive-suite-tests"
    base.mkdir(parents=True, exist_ok=True)
    return base


@dataclass(frozen=True)
class LabPlan:
    lab_id: str
    owner: str
    approver: str
    target_type: str
    categories: tuple[str, ...]
    output_root: Path
    notes: str


@dataclass(frozen=True)
class Finding:
    check_id: str
    category: str
    passed: bool
    message: str
    evidence: str


def ensure_inside(root: Path, candidate: Path) -> Path:
    resolved_root = root.resolve()
    resolved_candidate = candidate.resolve()
    if resolved_candidate != resolved_root and resolved_root not in resolved_candidate.parents:
        raise ValueError("output path must stay inside approved root")
    return resolved_candidate


def redact_text(text: str) -> str:
    text = SECRET_RE.sub(lambda match: f"{match.group(1)}=[REDACTED]", text)
    return EMAIL_RE.sub("[EMAIL]", text)


def normalize_username(raw_value: str) -> str:
    candidate = raw_value.strip().lower()
    if not USERNAME_RE.fullmatch(candidate):
        raise ValueError("username must use safe account-name characters")
    return candidate


def can_view_record(username: str, roles: tuple[str, ...], record_owner: str, restricted: bool) -> bool:
    if restricted and "security-reviewer" not in roles:
        return False
    if username == record_owner:
        return True
    return "security-reviewer" in roles


def load_plan(path: Path) -> LabPlan:
    data = json.loads(path.read_text(encoding="utf-8"))
    return LabPlan(
        lab_id=str(data["lab_id"]),
        owner=str(data["owner"]),
        approver=str(data["approver"]),
        target_type=str(data["target_type"]),
        categories=tuple(str(item) for item in data["categories"]),
        output_root=Path(data["output_root"]),
        notes=str(data.get("notes", "")),
    )


def validate_plan(plan: LabPlan) -> list[str]:
    issues: list[str] = []
    if not plan.lab_id.startswith("LAB-"):
        issues.append("lab id must start with LAB-")
    if not plan.owner.strip():
        issues.append("owner is required")
    if not plan.approver.strip():
        issues.append("approver is required")
    if plan.target_type not in ALLOWED_TARGET_TYPES:
        issues.append("target type must be local or training-only")
    unknown = sorted(set(plan.categories) - ALLOWED_CATEGORIES)
    if unknown:
        issues.append(f"unknown categories: {', '.join(unknown)}")
    scope_text = " ".join([plan.target_type, *plan.categories, plan.notes]).lower()
    if any(word in scope_text for word in BLOCKED_SCOPE_WORDS):
        issues.append("plan includes blocked live-system or harmful activity")
    return issues


def run_defensive_checks(plan: LabPlan) -> list[Finding]:
    findings: list[Finding] = []
    if "input-validation" in plan.categories:
        try:
            normalize_username("<script>alert(1)</script>")
            findings.append(Finding("CHK-INPUT-001", "input-validation", False, "script-like username was accepted", "raw=<script>"))
        except ValueError:
            findings.append(Finding("CHK-INPUT-001", "input-validation", True, "script-like username rejected", "safe rejection"))
    if "redaction" in plan.categories:
        sample = "owner=maya@example.test token=abc123456789"
        redacted = redact_text(sample)
        passed = "abc123456789" not in redacted and "maya@example.test" not in redacted
        findings.append(Finding("CHK-RED-001", "redaction", passed, "report text redacts email and token", redacted))
    if "access-control" in plan.categories:
        allowed = can_view_record("maya", ("employee",), "maya", restricted=False)
        denied = can_view_record("noah", ("employee",), "maya", restricted=True)
        findings.append(
            Finding(
                "CHK-AUTHZ-001",
                "access-control",
                allowed and not denied,
                "owner access allowed and restricted non-owner denied",
                "local policy fixture",
            )
        )
    return findings


def write_reports(plan: LabPlan, findings: list[Finding]) -> tuple[Path, Path]:
    report_root = ensure_inside(plan.output_root, plan.output_root / plan.lab_id)
    report_root.mkdir(parents=True, exist_ok=True)
    safe_findings = [
        Finding(item.check_id, item.category, item.passed, redact_text(item.message), redact_text(item.evidence))
        for item in findings
    ]
    json_path = report_root / "defensive-test-report.json"
    md_path = report_root / "defensive-test-report.md"
    payload = {
        "lab_id": plan.lab_id,
        "owner": plan.owner,
        "approver": plan.approver,
        "passed": sum(1 for item in safe_findings if item.passed),
        "failed": sum(1 for item in safe_findings if not item.passed),
        "findings": [asdict(item) for item in safe_findings],
    }
    json_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    lines = [
        f"# Defensive Test Report: {plan.lab_id}",
        "",
        f"- Owner: {plan.owner}",
        f"- Approver: {plan.approver}",
        f"- Passed: {payload['passed']}",
        f"- Failed: {payload['failed']}",
        "",
    ]
    for finding in safe_findings:
        status = "PASS" if finding.passed else "REVIEW"
        lines.extend(
            [
                f"## {finding.check_id}: {status}",
                "",
                f"- Category: {finding.category}",
                f"- Message: {finding.message}",
                f"- Evidence: {finding.evidence}",
                "",
            ]
        )
    md_path.write_text("\n".join(lines), encoding="utf-8")
    return json_path, md_path


def run_cli(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description="Run a local defensive security test suite.")
    parser.add_argument("plan", type=Path)
    args = parser.parse_args(argv)
    plan = load_plan(args.plan)
    issues = validate_plan(plan)
    if issues:
        raise SystemExit("; ".join(issues))
    findings = run_defensive_checks(plan)
    write_reports(plan, findings)
    print(f"ran {len(findings)} defensive checks for {plan.lab_id}")
    return 0


class DefensiveTestSuiteTests(unittest.TestCase):
    def make_plan(self, name: str, categories: tuple[str, ...] = ("input-validation", "redaction", "access-control")) -> LabPlan:
        output_root = workspace_temp_base() / name / "reports"
        output_root.mkdir(parents=True, exist_ok=True)
        return LabPlan(
            lab_id="LAB-SEC-1101",
            owner="appsec-trainee",
            approver="security-lead",
            target_type="local-fixture",
            categories=categories,
            output_root=output_root,
            notes="Use fictional local fixtures only.",
        )

    def test_valid_plan_has_no_issues(self) -> None:
        self.assertEqual([], validate_plan(self.make_plan("valid-plan")))

    def test_rejects_live_or_harmful_scope(self) -> None:
        plan = self.make_plan("bad-scope")
        risky = LabPlan(
            plan.lab_id,
            plan.owner,
            plan.approver,
            "internet",
            plan.categories,
            plan.output_root,
            "credential-guessing against production",
        )
        self.assertTrue(validate_plan(risky))

    def test_runs_expected_defensive_checks(self) -> None:
        findings = run_defensive_checks(self.make_plan("checks"))
        self.assertEqual(["access-control", "input-validation", "redaction"], sorted(item.category for item in findings))
        self.assertTrue(all(item.passed for item in findings))

    def test_report_redacts_sensitive_values(self) -> None:
        plan = self.make_plan("report-redaction")
        findings = [Finding("CHK-RED-999", "redaction", False, "token=secretvalue123", "maya@example.test token=secretvalue123")]
        json_path, md_path = write_reports(plan, findings)
        json_text = json_path.read_text(encoding="utf-8")
        md_text = md_path.read_text(encoding="utf-8")
        self.assertNotIn("secretvalue123", json_text)
        self.assertNotIn("maya@example.test", md_text)
        self.assertIn("[REDACTED]", md_text)

    def test_output_boundary_rejects_escape(self) -> None:
        plan = self.make_plan("boundary")
        with self.assertRaises(ValueError):
            ensure_inside(plan.output_root, plan.output_root.parent / "outside")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "test":
        unittest.main(argv=[sys.argv[0]])
    elif len(sys.argv) == 1:
        unittest.main(argv=[sys.argv[0]], exit=False)
    else:
        raise SystemExit(run_cli(sys.argv[1:]))
```

The suite is intentionally limited. It teaches how to package defensive checks, not how to probe unknown targets.

## ⚠️ Common Mistakes

- Adding network scans because "security test suite" sounds broad.
- Running tests against real accounts instead of local fixtures.
- Writing reports before validating approval and output boundaries.
- Allowing tests to print raw secrets in failure messages.
- Treating a local lab failure as full proof of production exposure.

## 💡 Reminder

The capstone is successful when another learner can rerun it, understand the scope, and review the report without seeing sensitive data.

## 🧼 Clean-Code Lens

- Keep plan validation, control checks, redaction, reporting, and CLI parsing separate.
- Use deterministic local checks.
- Summarize failures without raw secrets.
- Keep output inside the approved report root.
- Test the test suite's own safety boundaries.

## 🧪 Practice Tasks

1. Add a `--json-only` CLI option.
2. Add a `logging-review` category with one harmless local check.
3. Add a test that proves unknown categories are rejected.
4. Add a report section for "scope exclusions."
5. Add a failing fixture intentionally and confirm the report marks it as `REVIEW`.

## ✅ Knowledge Check

1. Why does the capstone validate the plan before running checks?
2. Which functions prevent raw secrets from appearing in reports?
3. Why are the checks local instead of network-based?
4. Which test proves access-control behavior stays defensive?
5. Why should the output path be checked before report writing?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: authorization, scope, fail closed, harm prevention
END

QUESTION 2
BEGIN
  CONSIDER: redact_text, write_reports, safe Finding copies
END

QUESTION 3
BEGIN
  CONSIDER: deterministic lab, no live target, beginner safety
END

QUESTION 4
BEGIN
  CONSIDER: CHK-AUTHZ-001, owner allowed, restricted non-owner denied
END

QUESTION 5
BEGIN
  CONSIDER: approved root, path escape, predictable artifacts
END
```

## 🔗 Resources

- [Python 3.14 `argparse`](https://docs.python.org/3.14/library/argparse.html)
- [Python 3.14 `json`](https://docs.python.org/3.14/library/json.html)
- [Python 3.14 `pathlib`](https://docs.python.org/3.14/library/pathlib.html)
- [Python 3.14 `re`](https://docs.python.org/3.14/library/re.html)
- [Python 3.14 `unittest`](https://docs.python.org/3.14/library/unittest.html)
- [OWASP Web Security Testing Guide](https://owasp.org/www-project-web-security-testing-guide/)
- [OWASP Application Security Verification Standard](https://owasp.org/www-project-application-security-verification-standard/)
- [NIST SP 800-115: Technical Guide to Information Security Testing and Assessment](https://csrc.nist.gov/pubs/sp/800/115/final)

## 🧭 Takeaways

- Defensive security test suites need authorization and scope checks.
- Local fixtures can teach serious security thinking safely.
- Reports must be useful and redacted.
- Tests should protect the security controls and the safety of the suite itself.

