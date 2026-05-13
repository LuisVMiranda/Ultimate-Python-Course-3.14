# 06 - Defensive Automation Project Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Combine scope validation, evidence collection, redaction, reporting, and tests.
- Build a defensive automation project that uses only local fictional fixtures.
- Keep file reads and writes inside approved roots.
- Produce portfolio-ready JSON and Markdown reports.
- Explain the project to a reviewer with clear safety boundaries.

## 🧠 Layman Explanation

This final capstone is the complete safety inspection workflow. It checks the work order, reviews approved local files, summarizes what it found, writes safe reports, and tests its own guardrails.

It is intentionally defensive. It does not attack services, scan networks, guess credentials, or inspect real user data.

> Mental model: the best beginner security capstone is a trustworthy local tool with clear limits and strong evidence.

## 🌍 Why This Matters

This project ties together the Cybersecurity, Testing and Quality, Performance and Concurrency, Packaging and Distribution, and Proofreading lenses:

- Security: authorization, local scope, redaction, and privacy.
- Testing: deterministic fixtures and guardrail tests.
- Performance: bounded scans and chunked hashing.
- Packaging: project layout that can become a CLI package later.
- Learning experience: readable reports and clear portfolio explanation.

## 📚 Concept Walkthrough

| Piece | Job | Safety Boundary |
|---|---|---|
| Plan | Defines approved work | Reject blocked scope words |
| Collector | Reads local fixture files | Enforce root, suffix, and size limits |
| Analyzer | Converts records into findings | Use neutral labels |
| Reporter | Writes artifacts | Redact and stay inside report root |
| Tests | Prove behavior | Use fictional deterministic data |

## 💻 Code Example

```python
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import unittest
from dataclasses import asdict, dataclass
from pathlib import Path


ALLOWED_CATEGORIES = {"secret-review", "privacy-review", "integrity-review"}
ALLOWED_SUFFIXES = (".txt", ".log", ".json")
BLOCKED_SCOPE_WORDS = {"production", "internet", "exploit", "credential-guessing", "denial-of-service"}
SECRET_RE = re.compile(r"(?i)(token|password|api[_-]?key)\s*[:=]\s*([^\s,;]+)")
EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")


@dataclass(frozen=True)
class CapstonePlan:
    project_id: str
    owner: str
    approver: str
    source_root: Path
    report_root: Path
    categories: tuple[str, ...]
    max_file_bytes: int
    notes: str


@dataclass(frozen=True)
class EvidenceRecord:
    relative_path: str
    size_bytes: int
    sha256: str
    preview: str
    flags: tuple[str, ...]


@dataclass(frozen=True)
class Finding:
    finding_id: str
    category: str
    severity: str
    message: str
    evidence_path: str


def workspace_temp_base() -> Path:
    base = Path.cwd() / ".verification-temp" / "month12-capstone-tests"
    base.mkdir(parents=True, exist_ok=True)
    return base


def ensure_inside(root: Path, candidate: Path) -> Path:
    resolved_root = root.resolve()
    resolved_candidate = candidate.resolve()
    if resolved_candidate != resolved_root and resolved_root not in resolved_candidate.parents:
        raise ValueError("path must stay inside approved root")
    return resolved_candidate


def redact_text(text: str) -> str:
    text = SECRET_RE.sub(lambda match: f"{match.group(1)}=[REDACTED]", text)
    return EMAIL_RE.sub("[EMAIL]", text)


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(8192), b""):
            digest.update(chunk)
    return digest.hexdigest()


def load_plan(path: Path) -> CapstonePlan:
    data = json.loads(path.read_text(encoding="utf-8"))
    return CapstonePlan(
        project_id=str(data["project_id"]),
        owner=str(data["owner"]),
        approver=str(data["approver"]),
        source_root=Path(data["source_root"]),
        report_root=Path(data["report_root"]),
        categories=tuple(str(item) for item in data["categories"]),
        max_file_bytes=int(data.get("max_file_bytes", 20_000)),
        notes=str(data.get("notes", "")),
    )


def validate_plan(plan: CapstonePlan) -> list[str]:
    issues: list[str] = []
    if not plan.project_id.startswith("CAP-"):
        issues.append("project id must start with CAP-")
    if not plan.owner.strip():
        issues.append("owner is required")
    if not plan.approver.strip():
        issues.append("approver is required")
    unknown = sorted(set(plan.categories) - ALLOWED_CATEGORIES)
    if unknown:
        issues.append(f"unknown categories: {', '.join(unknown)}")
    if plan.max_file_bytes < 1_000 or plan.max_file_bytes > 1_000_000:
        issues.append("max_file_bytes must be between 1000 and 1000000")
    scope_text = " ".join([plan.notes, *plan.categories]).lower()
    if any(word in scope_text for word in BLOCKED_SCOPE_WORDS):
        issues.append("plan includes blocked live-system or harmful activity")
    return issues


def collect_evidence(plan: CapstonePlan) -> list[EvidenceRecord]:
    root = plan.source_root.resolve()
    records: list[EvidenceRecord] = []
    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue
        safe_path = ensure_inside(root, path)
        if safe_path.suffix.lower() not in ALLOWED_SUFFIXES:
            continue
        size = safe_path.stat().st_size
        if size > plan.max_file_bytes:
            records.append(EvidenceRecord(str(safe_path.relative_to(root)), size, "", "", ("skipped-too-large",)))
            continue
        text = safe_path.read_text(encoding="utf-8", errors="replace")
        flags: list[str] = []
        if "secret-review" in plan.categories and SECRET_RE.search(text):
            flags.append("secret-like-text")
        if "privacy-review" in plan.categories and EMAIL_RE.search(text):
            flags.append("email-like-text")
        records.append(
            EvidenceRecord(
                relative_path=str(safe_path.relative_to(root)),
                size_bytes=size,
                sha256=file_sha256(safe_path),
                preview=redact_text(text[:160]),
                flags=tuple(flags),
            )
        )
    return records


def analyze_records(records: list[EvidenceRecord]) -> list[Finding]:
    findings: list[Finding] = []
    for index, record in enumerate(records, start=1):
        if "skipped-too-large" in record.flags:
            findings.append(
                Finding(f"FND-{index:03}", "integrity-review", "review", "File skipped because it exceeded the configured size limit.", record.relative_path)
            )
        for flag in record.flags:
            if flag == "secret-like-text":
                findings.append(Finding(f"FND-{index:03}-S", "secret-review", "review", "Secret-like text found in redacted preview.", record.relative_path))
            if flag == "email-like-text":
                findings.append(Finding(f"FND-{index:03}-P", "privacy-review", "review", "Email-like text found in redacted preview.", record.relative_path))
    return findings


def write_reports(plan: CapstonePlan, records: list[EvidenceRecord], findings: list[Finding]) -> tuple[Path, Path]:
    report_dir = ensure_inside(plan.report_root, plan.report_root / plan.project_id)
    report_dir.mkdir(parents=True, exist_ok=True)
    safe_records = [
        EvidenceRecord(item.relative_path, item.size_bytes, item.sha256, redact_text(item.preview), item.flags)
        for item in records
    ]
    payload = {
        "project_id": plan.project_id,
        "owner": plan.owner,
        "approver": plan.approver,
        "record_count": len(safe_records),
        "finding_count": len(findings),
        "records": [asdict(item) for item in safe_records],
        "findings": [asdict(item) for item in findings],
        "limitations": ["local fictional fixtures only", "no network scanning", "no credential guessing"],
    }
    json_path = report_dir / "defensive-automation-report.json"
    md_path = report_dir / "defensive-automation-report.md"
    json_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    lines = [
        f"# Defensive Automation Report: {plan.project_id}",
        "",
        f"- Owner: {plan.owner}",
        f"- Approver: {plan.approver}",
        f"- Evidence records: {len(safe_records)}",
        f"- Findings: {len(findings)}",
        "- Scope: local fictional fixtures only",
        "",
        "## Findings",
        "",
    ]
    if not findings:
        lines.append("No review findings were produced from the approved fixtures.")
    for item in findings:
        lines.extend(
            [
                f"### {item.finding_id}: {item.severity.upper()}",
                "",
                f"- Category: {item.category}",
                f"- Message: {item.message}",
                f"- Evidence path: `{item.evidence_path}`",
                "",
            ]
        )
    md_path.write_text("\n".join(lines), encoding="utf-8")
    return json_path, md_path


def run_project(plan_path: Path) -> tuple[Path, Path]:
    plan = load_plan(plan_path)
    issues = validate_plan(plan)
    if issues:
        raise ValueError("; ".join(issues))
    ensure_inside(plan.source_root, plan.source_root)
    ensure_inside(plan.report_root, plan.report_root)
    records = collect_evidence(plan)
    findings = analyze_records(records)
    return write_reports(plan, records, findings)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Run a local defensive automation portfolio capstone.",
        suggest_on_error=True,
    )
    parser.add_argument("plan", type=Path)
    return parser


def run_cli(argv: list[str]) -> int:
    args = build_parser().parse_args(argv)
    json_path, md_path = run_project(args.plan)
    print(f"wrote reports: {json_path.name}, {md_path.name}")
    return 0


class DefensiveAutomationCapstoneTests(unittest.TestCase):
    def make_fixture_project(self, name: str) -> Path:
        base = workspace_temp_base() / name
        source = base / "fixtures"
        reports = base / "reports"
        source.mkdir(parents=True, exist_ok=True)
        reports.mkdir(parents=True, exist_ok=True)
        (source / "app.log").write_text("user=maya@example.test token=abc123 status=failed", encoding="utf-8")
        (source / "notes.txt").write_text("integrity review note for fictional fixture", encoding="utf-8")
        plan_path = base / "plan.json"
        plan_path.write_text(
            json.dumps(
                {
                    "project_id": "CAP-SEC-1201",
                    "owner": "learner",
                    "approver": "course-mentor",
                    "source_root": str(source),
                    "report_root": str(reports),
                    "categories": ["secret-review", "privacy-review", "integrity-review"],
                    "max_file_bytes": 20_000,
                    "notes": "Authorized local fictional fixture review only.",
                },
                indent=2,
            ),
            encoding="utf-8",
        )
        return plan_path

    def test_plan_validation_rejects_blocked_scope(self) -> None:
        base = workspace_temp_base() / "blocked"
        plan = CapstonePlan("CAP-SEC-1201", "learner", "mentor", base, base / "reports", ("secret-review",), 20_000, "scan internet")
        self.assertTrue(validate_plan(plan))

    def test_collection_redacts_secret_and_email_previews(self) -> None:
        plan = load_plan(self.make_fixture_project("redaction"))
        records = collect_evidence(plan)
        combined = "\n".join(record.preview for record in records)
        self.assertNotIn("abc123", combined)
        self.assertNotIn("maya@example.test", combined)
        self.assertIn("[REDACTED]", combined)
        self.assertIn("[EMAIL]", combined)

    def test_reports_are_written_inside_report_root(self) -> None:
        plan_path = self.make_fixture_project("reports")
        json_path, md_path = run_project(plan_path)
        plan = load_plan(plan_path)
        self.assertIn(plan.report_root.resolve(), json_path.resolve().parents)
        self.assertTrue(md_path.exists())

    def test_findings_are_created_for_review_flags(self) -> None:
        plan = load_plan(self.make_fixture_project("findings"))
        findings = analyze_records(collect_evidence(plan))
        categories = {finding.category for finding in findings}
        self.assertIn("secret-review", categories)
        self.assertIn("privacy-review", categories)

    def test_output_boundary_rejects_escape(self) -> None:
        root = workspace_temp_base() / "boundary" / "reports"
        with self.assertRaises(ValueError):
            ensure_inside(root, root.parent / "outside")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "test":
        unittest.main(argv=[sys.argv[0]])
    elif len(sys.argv) == 1:
        unittest.main(argv=[sys.argv[0]], exit=False)
    else:
        raise SystemExit(run_cli(sys.argv[1:]))
```

The capstone code is written as one file for teaching convenience. In a real portfolio repository, split it into modules such as `models.py`, `scope.py`, `collect.py`, `report.py`, `cli.py`, and `tests/`.

## ⚠️ Common Mistakes

- Letting the tool inspect folders that were not approved.
- Using real incident data to make the portfolio look impressive.
- Forgetting to test redaction and path boundaries.
- Reporting raw evidence instead of safe summaries.
- Presenting the project as a complete security platform instead of a focused defensive tool.

## 💡 Reminder

This project should make a reviewer think: "This learner can build useful tools and understands security boundaries."

## 🧼 Clean-Code Lens

- Keep scope validation before collection.
- Keep collection, analysis, reporting, and CLI code separate when moving to a real repository.
- Use chunked hashing for predictable memory use.
- Store redacted previews, not raw sensitive excerpts.
- Test the guardrails that would be most costly to break.

## 🧪 Practice Tasks

1. Split the capstone into `models.py`, `collect.py`, `report.py`, and `cli.py`.
2. Add a `--json-only` CLI option.
3. Add a README section that lists safety boundaries and limitations.
4. Add a test for files skipped because they are too large.
5. Add a portfolio screenshot or sample report that contains only fictional redacted data.

## ✅ Knowledge Check

1. Why does `run_project` validate the plan before collecting evidence?
2. Which functions protect against leaking sensitive text?
3. Why does the collector use suffix and size limits?
4. Which tests prove the reports are safe to write and share?
5. What should change before turning the teaching file into a real portfolio repository?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: authorization, fail closed, local scope
END

QUESTION 2
BEGIN
  CONSIDER: redact_text, collect_evidence, write_reports
END

QUESTION 3
BEGIN
  CONSIDER: expected files, bounded reads, predictable runtime
END

QUESTION 4
BEGIN
  CONSIDER: report root parents, redaction assertions, path boundary test
END

QUESTION 5
BEGIN
  CONSIDER: split modules, package layout, README, tests directory
END
```

## 🔗 Resources

- [Python 3.14 `argparse`](https://docs.python.org/3.14/library/argparse.html)
- [Python 3.14 `hashlib`](https://docs.python.org/3.14/library/hashlib.html)
- [Python 3.14 `json`](https://docs.python.org/3.14/library/json.html)
- [Python 3.14 `pathlib`](https://docs.python.org/3.14/library/pathlib.html)
- [Python 3.14 `unittest`](https://docs.python.org/3.14/library/unittest.html)
- [Python Packaging User Guide: Packaging Python Projects](https://packaging.python.org/en/latest/tutorials/packaging-projects/)
- [OWASP Application Security Verification Standard](https://owasp.org/www-project-application-security-verification-standard/)
- [NIST SP 800-61 Rev. 2](https://csrc.nist.gov/pubs/sp/800/61/r2/final)

## 🧭 Takeaways

- A portfolio capstone needs defensive scope, not dramatic behavior.
- Local fixtures can demonstrate real engineering discipline.
- Redaction, path boundaries, and tests are core security features.
- The final README should explain value, evidence, and limits.

