# 06 - Dependency Risk Reporter Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Build a local dependency risk reporter for approved project fixtures.
- Parse `requirements.txt` and `pyproject.toml` without installing dependencies.
- Label unpinned dependencies, broad ranges, direct references, editable installs, and similar names.
- Write JSON and Markdown reports with neutral review language.
- Test parser behavior, name normalization, findings, and report output.
- Keep supply-chain analysis defensive, bounded, and privacy-aware.

## 🧠 Layman Explanation

This capstone is a careful project inventory assistant. It reads the dependency lists a team already approved for review, points out items that deserve a second look, and writes a report a human can use.

It does not download packages. It does not test malware. It does not decide that a dependency is bad.

> Mental model: the reporter turns dependency files into a "please confirm these choices" checklist.

## 🌍 Why This Matters

This project is realistic portfolio evidence for secure development, application security, DevOps collaboration, and SOC-adjacent support work. It shows that you can parse project metadata, avoid unsafe investigation habits, communicate uncertainty, protect sensitive details, and write tests for security tooling.

The capstone combines this month's themes: supply-chain scope, metadata parsing, version policy, name-confusion review, neutral reports, and local-only execution.

## 📚 Concept Walkthrough

| Component | Responsibility | Safety Rule |
|---|---|---|
| Collector | Find approved dependency files | Stay inside workspace and enforce size limits |
| Parser | Extract dependency records | Preserve raw strings and parse issues |
| Analyzer | Create review findings | Use labels, evidence, and next steps |
| Reporter | Write JSON and Markdown | Redact private URLs and avoid accusations |
| Tests | Prove behavior | Use deterministic local fixtures only |

The capstone treats dependency files as sensitive engineering evidence. Reports should be useful inside a team without exposing private package names or source URLs unnecessarily.

## 💻 Code Example

```python
from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
import tomllib
import unittest
from collections import Counter
from dataclasses import asdict, dataclass
from difflib import SequenceMatcher
from pathlib import Path


MAX_FILE_BYTES = 1_000_000
DEPENDENCY_FILES = {"requirements.txt", "requirements-dev.txt", "pyproject.toml"}
APPROVED_NAMES = {"requests", "httpx", "pytest", "rich", "company-data-client"}


@dataclass(frozen=True)
class DependencyRecord:
    name: str
    raw: str
    source_file: str
    group: str


@dataclass(frozen=True)
class ParseIssue:
    source_file: str
    message: str
    preview: str


@dataclass(frozen=True)
class ReviewFinding:
    label: str
    package: str
    severity: str
    evidence: str
    next_step: str


@dataclass(frozen=True)
class DependencyReviewResult:
    files_reviewed: int
    dependencies: list[DependencyRecord]
    parse_issues: list[ParseIssue]
    findings: list[ReviewFinding]


def ensure_inside_workspace(workspace: Path, candidate: Path) -> Path:
    root = workspace.resolve()
    resolved = candidate.resolve()
    if resolved != root and root not in resolved.parents:
        raise ValueError("path must stay inside the approved workspace")
    return resolved


def normalize_name(name: str) -> str:
    normalized = name.strip().lower().replace("_", "-").replace(".", "-")
    while "--" in normalized:
        normalized = normalized.replace("--", "-")
    return normalized


def dependency_name(requirement: str) -> str:
    cleaned = requirement.strip()
    if cleaned.startswith("-e "):
        cleaned = cleaned[3:].strip()
    if " @ " in cleaned:
        cleaned = cleaned.split(" @ ", 1)[0]
    for marker in ["==", "~=", ">=", "<=", "!=", ">", "<", ";", "["]:
        if marker in cleaned:
            cleaned = cleaned.split(marker, 1)[0]
    cleaned = cleaned.rsplit("/", 1)[-1]
    cleaned = cleaned.removesuffix(".git")
    return normalize_name(cleaned or "unknown")


def parse_requirements_text(text: str, source_file: str) -> tuple[list[DependencyRecord], list[ParseIssue]]:
    records: list[DependencyRecord] = []
    issues: list[ParseIssue] = []
    for line_number, line in enumerate(text.splitlines(), start=1):
        cleaned = line.strip()
        if not cleaned or cleaned.startswith("#"):
            continue
        if cleaned.startswith("--index-url") or cleaned.startswith("--extra-index-url"):
            issues.append(ParseIssue(source_file, "index configuration requires manual review", f"line {line_number}: {cleaned[:40]}"))
            continue
        if cleaned.startswith("-") and not cleaned.startswith("-e "):
            issues.append(ParseIssue(source_file, "unsupported requirements option", f"line {line_number}: {cleaned[:40]}"))
            continue
        records.append(DependencyRecord(dependency_name(cleaned), cleaned, source_file, "requirements"))
    return records, issues


def parse_pyproject_text(text: str, source_file: str) -> tuple[list[DependencyRecord], list[ParseIssue]]:
    try:
        data = tomllib.loads(text)
    except tomllib.TOMLDecodeError as exc:
        return [], [ParseIssue(source_file, f"TOML parse error: {exc}", "pyproject.toml")]

    records: list[DependencyRecord] = []
    project = data.get("project", {})
    if isinstance(project, dict):
        for requirement in project.get("dependencies", []):
            records.append(DependencyRecord(dependency_name(requirement), requirement, source_file, "project.dependencies"))
        optional = project.get("optional-dependencies", {})
        if isinstance(optional, dict):
            for group, requirements in optional.items():
                for requirement in requirements:
                    records.append(DependencyRecord(dependency_name(requirement), requirement, source_file, f"optional.{group}"))

    build_system = data.get("build-system", {})
    if isinstance(build_system, dict):
        for requirement in build_system.get("requires", []):
            records.append(DependencyRecord(dependency_name(requirement), requirement, source_file, "build-system.requires"))

    if not records:
        return [], [ParseIssue(source_file, "no dependencies found in supported pyproject sections", "project/build-system")]
    return records, []


def collect_dependency_files(workspace: Path) -> list[Path]:
    root = workspace.resolve()
    files: list[Path] = []
    for path in sorted(root.rglob("*")):
        resolved = ensure_inside_workspace(root, path)
        if resolved.is_file() and resolved.name in DEPENDENCY_FILES and resolved.stat().st_size <= MAX_FILE_BYTES:
            files.append(resolved)
    return files


def closest_approved_name(name: str, approved: set[str]) -> tuple[str, float]:
    best_name = ""
    best_score = 0.0
    for candidate in approved:
        score = SequenceMatcher(None, normalize_name(name), normalize_name(candidate)).ratio()
        if score > best_score:
            best_name = candidate
            best_score = score
    return best_name, best_score


def redact_source(text: str) -> str:
    redacted = re.sub(r"(token=|password=|api_key=)[^&\s]+", r"\1[REDACTED]", text)
    redacted = redacted.replace("https://packages.example.invalid/private/", "https://packages.example.invalid/[PRIVATE]/")
    return redacted


def review_dependency(record: DependencyRecord, approved_names: set[str] = APPROVED_NAMES) -> list[ReviewFinding]:
    findings: list[ReviewFinding] = []
    raw = record.raw
    normalized_approved = {normalize_name(name) for name in approved_names}
    closest, score = closest_approved_name(record.name, approved_names)

    if raw.startswith("-e "):
        findings.append(ReviewFinding("editable_install_review", record.name, "high", "editable install is present", "Confirm this is development-only and not used in release builds."))
    if " @ " in raw or "://" in raw:
        findings.append(ReviewFinding("direct_reference_review", record.name, "high", f"source={redact_source(raw)}", "Confirm approved source, integrity evidence, and credential hygiene."))
    if "==" not in raw and "--hash=" not in raw and not raw.startswith("-e "):
        if any(operator in raw for operator in [">=", ">", "<=", "<", "~=", "!="]):
            findings.append(ReviewFinding("range_version_review", record.name, "medium", f"{record.name} uses a range-style specifier", "Confirm lockfile or resolver policy."))
        else:
            findings.append(ReviewFinding("unpinned_dependency_review", record.name, "medium", f"{record.name} has no visible version specifier", "Add a pin, lockfile, or documented reason."))
    if "==" in raw and "--hash=" not in raw:
        findings.append(ReviewFinding("pin_without_hash_note", record.name, "low", f"{record.name} is pinned without hash evidence in this file", "Confirm whether hashes are stored in a lockfile."))
    if normalize_name(record.name) not in normalized_approved and score >= 0.82:
        findings.append(ReviewFinding("similar_name_review", record.name, "high", f"name is {score:.0%} similar to approved name '{closest}'", "Confirm this is not a typo or dependency-confusion issue."))
    elif normalize_name(record.name) not in normalized_approved:
        findings.append(ReviewFinding("new_dependency_review", record.name, "low", f"{record.name} is not in the approved training list", "Review owner, purpose, source, and update policy."))
    return findings


def analyze_workspace(workspace: Path) -> DependencyReviewResult:
    files = collect_dependency_files(workspace)
    dependencies: list[DependencyRecord] = []
    issues: list[ParseIssue] = []

    for path in files:
        text = path.read_text(encoding="utf-8")
        if path.name == "pyproject.toml":
            parsed, parse_issues = parse_pyproject_text(text, path.name)
        else:
            parsed, parse_issues = parse_requirements_text(text, path.name)
        dependencies.extend(parsed)
        issues.extend(parse_issues)

    findings = [finding for dependency in dependencies for finding in review_dependency(dependency)]
    return DependencyReviewResult(len(files), dependencies, issues, findings)


def build_report(result: DependencyReviewResult) -> dict[str, object]:
    severity_order = {"high": 0, "medium": 1, "low": 2}
    sorted_findings = sorted(result.findings, key=lambda item: (severity_order.get(item.severity, 9), item.package, item.label))
    label_counts = Counter(finding.label for finding in sorted_findings)
    return {
        "generated_by": "training-dependency-risk-reporter",
        "scope_note": "Approved local dependency files only; findings are review prompts, not proof of compromise.",
        "summary": {
            "files_reviewed": result.files_reviewed,
            "dependencies_seen": len(result.dependencies),
            "parse_issues": len(result.parse_issues),
            "findings": len(sorted_findings),
            "label_counts": dict(sorted(label_counts.items())),
        },
        "parse_issues": [asdict(issue) for issue in result.parse_issues],
        "findings": [asdict(finding) for finding in sorted_findings],
    }


def write_reports(payload: dict[str, object], output_dir: Path) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "dependency-risk-report.json").write_text(json.dumps(payload, indent=2, sort_keys=True), encoding="utf-8")

    summary = payload["summary"]
    findings = payload["findings"]
    issues = payload["parse_issues"]
    if not isinstance(summary, dict) or not isinstance(findings, list) or not isinstance(issues, list):
        raise TypeError("report payload has invalid shape")

    lines = [
        "# Dependency Risk Report",
        "",
        str(payload["scope_note"]),
        "",
        "## Summary",
        "",
        f"- Files reviewed: {summary['files_reviewed']}",
        f"- Dependencies seen: {summary['dependencies_seen']}",
        f"- Parse issues: {summary['parse_issues']}",
        f"- Review findings: {summary['findings']}",
        "",
        "## Findings",
        "",
    ]
    if findings:
        for finding in findings:
            if isinstance(finding, dict):
                evidence = redact_source(str(finding["evidence"]))
                lines.append(f"- `{finding['severity']}` `{finding['label']}` `{finding['package']}`: {evidence} Next: {finding['next_step']}")
    else:
        lines.append("- No dependency review labels were generated from the approved fixtures.")
    lines.extend(["", "## Parse Issues", ""])
    if issues:
        for issue in issues:
            if isinstance(issue, dict):
                lines.append(f"- `{issue['source_file']}`: {issue['message']}")
    else:
        lines.append("- No parser issues found.")
    lines.extend(["", "## Handoff", "", "- Confirm dependency purpose and owner before escalation.", "- Keep private package names and source URLs restricted.", "- Treat this report as triage evidence, not a final approval decision."])
    (output_dir / "dependency-risk-report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="dependency-risk-reporter", suggest_on_error=True)
    parser.add_argument("--workspace", required=True)
    parser.add_argument("--output-dir", required=True)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    workspace = Path(args.workspace)
    output_dir = Path(args.output_dir)
    result = analyze_workspace(workspace)
    write_reports(build_report(result), output_dir)
    return 1 if result.findings or result.parse_issues else 0


class DependencyRiskReporterTests(unittest.TestCase):
    def setUp(self) -> None:
        self.base = Path(".verification-temp/cyber-month05-capstone")
        if self.base.exists():
            shutil.rmtree(self.base)
        self.workspace = self.base / "project"
        self.output = self.base / "out"
        self.workspace.mkdir(parents=True)
        self.output.mkdir(parents=True)
        (self.workspace / "requirements.txt").write_text(
            "\n".join(
                [
                    "requests==2.32.0",
                    "request==2.0.0",
                    "rich",
                    "internal-client @ https://packages.example.invalid/private/internal-client.tar.gz?token=abc",
                    "-e ../local-tool",
                    "--extra-index-url https://packages.example.invalid/simple",
                ]
            )
            + "\n",
            encoding="utf-8",
        )
        (self.workspace / "pyproject.toml").write_text(
            """
[build-system]
requires = ["setuptools>=70"]

[project]
name = "training-app"
dependencies = ["httpx~=0.27"]

[project.optional-dependencies]
test = ["pytest==8.2.0"]
""".strip(),
            encoding="utf-8",
        )

    def tearDown(self) -> None:
        if self.base.exists():
            shutil.rmtree(self.base)

    def test_analyzer_reports_dependency_findings(self) -> None:
        result = analyze_workspace(self.workspace)
        labels = {finding.label for finding in result.findings}
        self.assertEqual(result.files_reviewed, 2)
        self.assertGreaterEqual(len(result.dependencies), 7)
        self.assertEqual(len(result.parse_issues), 1)
        self.assertIn("similar_name_review", labels)
        self.assertIn("direct_reference_review", labels)
        self.assertIn("unpinned_dependency_review", labels)

    def test_normalization_matches_packaging_style_names(self) -> None:
        self.assertEqual(normalize_name("Company_Data.Client"), "company-data-client")

    def test_bad_pyproject_becomes_parse_issue(self) -> None:
        records, issues = parse_pyproject_text("[project\nname = 'broken'", "pyproject.toml")
        self.assertEqual(records, [])
        self.assertEqual(len(issues), 1)

    def test_report_files_are_written_and_redacted(self) -> None:
        exit_code = main(["--workspace", str(self.workspace), "--output-dir", str(self.output)])
        self.assertEqual(exit_code, 1)
        report = (self.output / "dependency-risk-report.md").read_text(encoding="utf-8")
        self.assertIn("Dependency Risk Report", report)
        self.assertIn("[REDACTED]", report)
        self.assertTrue((self.output / "dependency-risk-report.json").exists())


if __name__ == "__main__":
    if len(sys.argv) == 1:
        unittest.main()
    else:
        raise SystemExit(main())
```

Run this in the course verification environment as a normal script. With no arguments, it runs the embedded tests. With arguments, it writes report files from approved local dependency fixtures.

## ⚠️ Common Mistakes

- Turning a local dependency reporter into a live package-index scanner.
- Forgetting that direct URLs can expose tokens or private package locations.
- Reporting similar package names as confirmed typosquatting.
- Ignoring parser issues because findings feel more interesting.
- Skipping tests for malformed files and generated report output.

## 💡 Reminder

The capstone is successful when a reviewer can see scope, dependency evidence, labels, and next steps without guessing what the tool did.

## 🧼 Clean-Code Lens

- Keep collection, parsing, analysis, reporting, and CLI parsing separate.
- Use dataclasses for structured dependency evidence.
- Normalize names before comparison.
- Redact sensitive source details before writing reports.
- Use deterministic fixtures and tests instead of live registry calls.

## 🧪 Practice Tasks

1. Add support for `requirements-dev.txt` severity overrides.
2. Add a `--approved-names` JSON fixture option.
3. Add a finding for missing `requires-python` in `pyproject.toml`.
4. Add one test for a dependency line with an environment marker.
5. Write a README paragraph that explains why the tool does not install packages.

## ✅ Knowledge Check

1. Why does this capstone avoid downloading packages?
2. Why are parse issues included in the final report?
3. Why does the reporter include both JSON and Markdown outputs?
4. Why is name similarity a high-priority review signal but not proof of compromise?
5. What makes this capstone useful portfolio evidence?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  CONSIDER: no code execution, no untrusted installs, local fixture scope
END

CHECK 2
BEGIN
  CONSIDER: data quality, missing evidence, incomplete review
END

CHECK 3
BEGIN
  CONSIDER: machine-readable automation, human handoff, repeatability
END

CHECK 4
BEGIN
  CONSIDER: false positives, typosquatting risk, human confirmation
END

CHECK 5
BEGIN
  CONSIDER: parsing, validation, reporting, tests, security communication
END
```

## 🔗 Resources

- [Python 3.14 `argparse`](https://docs.python.org/3.14/library/argparse.html)
- [Python 3.14 `tomllib`](https://docs.python.org/3.14/library/tomllib.html)
- [Python 3.14 `json`](https://docs.python.org/3.14/library/json.html)
- [Python 3.14 `unittest`](https://docs.python.org/3.14/library/unittest.html)
- [Python Packaging User Guide: `pyproject.toml` specification](https://packaging.python.org/en/latest/specifications/pyproject-toml/)
- [pip documentation: `pip inspect`](https://pip.pypa.io/en/stable/cli/pip_inspect/)
- [OWASP CI/CD Security Risks: Dependency Chain Abuse](https://owasp.org/www-project-top-10-ci-cd-security-risks/CICD-SEC-03-Dependency-Chain-Abuse)

## 🧭 Takeaways

- A dependency risk reporter can teach supply-chain awareness without touching live package indexes.
- Strong findings combine label, evidence, severity, and next step.
- Tests prove that the tool handles parsing, name normalization, redaction, and report output.
