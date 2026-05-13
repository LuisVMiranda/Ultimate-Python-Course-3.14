# 06 - Vulnerable-Pattern Review Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Build a local vulnerable-pattern review tool.
- Validate review notes for evidence, category, location, and remediation hints.
- Classify common web-security review categories without exploit instructions.
- Redact sensitive tokens, cookies, passwords, and authorization headers.
- Generate JSON and Markdown reports for engineering review.
- Test validation, redaction, sorting, and report output.

## 🧠 Layman Explanation

This capstone is a careful code-review assistant. It reads approved local notes about a fictional Python web app, checks that each note has enough evidence to discuss, labels the type of defensive concern, and writes a report that a team can use for remediation.

It does not attack a website. It does not scan a target. It does not prove a vulnerability. It helps a developer organize what should be reviewed and fixed.

> Mental model: the tool turns messy security observations into a calm repair list.

## 🌍 Why This Matters

Application security work is often collaborative. Developers, reviewers, product owners, and security staff need reports that are specific enough to fix but careful enough not to leak secrets or overstate evidence.

This project creates portfolio evidence for secure development, code review, defensive automation, and technical communication. It also reinforces Python fundamentals: dataclasses, JSON parsing, sorting, redaction, file output, command-line design, and `unittest`.

## 📚 Concept Walkthrough

| Component | Responsibility | Safety Rule |
|---|---|---|
| Loader | Read approved local JSON | Enforce workspace and size limits |
| Validator | Check every review item | Require category, location, evidence, and remediation |
| Classifier | Normalize categories | Use defensive labels only |
| Redactor | Remove sensitive values | Redact cookies, tokens, passwords, and authorization headers |
| Reporter | Write JSON and Markdown | Separate evidence from next steps |
| Tests | Prove behavior | Use deterministic local fixtures |

The review categories are intentionally narrow: XSS, SQL injection, CSRF, session, authentication, authorization, and general input validation.

## 💻 Code Example

```python
from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
import unittest
from dataclasses import asdict, dataclass
from pathlib import Path


MAX_REVIEW_BYTES = 1_000_000
ALLOWED_CATEGORIES = {
    "xss": "Output encoding review",
    "sql-injection": "Parameterized query review",
    "csrf": "State-changing request review",
    "session": "Session cookie review",
    "authentication": "Authentication review",
    "authorization": "Authorization review",
    "input-validation": "Input validation review",
}
SEVERITY_SCORES = {"low": 1, "medium": 2, "high": 3}


@dataclass(frozen=True)
class ReviewItem:
    item_id: str
    category: str
    location: str
    evidence: str
    severity: str
    confidence: str
    remediation_hint: str


@dataclass(frozen=True)
class ReviewReport:
    app_name: str
    owner: str
    items: tuple[ReviewItem, ...]


def ensure_inside_workspace(workspace: Path, candidate: Path) -> Path:
    root = workspace.resolve()
    resolved = candidate.resolve()
    if resolved != root and root not in resolved.parents:
        raise ValueError("review path must stay inside the approved workspace")
    return resolved


def redact(text: str) -> str:
    patterns = [
        (r"(?i)(authorization:\s*bearer\s+)[a-z0-9._-]+", r"\1[REDACTED]"),
        (r"(?i)(cookie:\s*)[^;\n]+", r"\1[REDACTED]"),
        (r"(?i)(session_id=)[a-z0-9._-]+", r"\1[REDACTED]"),
        (r"(?i)(csrf_token=)[a-z0-9._-]+", r"\1[REDACTED]"),
        (r"(?i)(password=)[^\s&]+", r"\1[REDACTED]"),
        (r"(?i)(api_key=)[^\s&]+", r"\1[REDACTED]"),
    ]
    cleaned = text
    for pattern, replacement in patterns:
        cleaned = re.sub(pattern, replacement, cleaned)
    return cleaned[:900] + ("...[TRUNCATED]" if len(cleaned) > 900 else "")


def load_report(path: Path, workspace: Path | None = None) -> ReviewReport:
    if workspace is not None:
        path = ensure_inside_workspace(workspace, path)
    if path.stat().st_size > MAX_REVIEW_BYTES:
        raise ValueError("review file is too large for this training tool")
    data = json.loads(path.read_text(encoding="utf-8"))
    return ReviewReport(
        app_name=str(data["app_name"]),
        owner=str(data["owner"]),
        items=tuple(ReviewItem(**item) for item in data.get("items", [])),
    )


def validate_report(report: ReviewReport) -> list[str]:
    problems: list[str] = []
    if not report.app_name.strip():
        problems.append("report: missing app name")
    if not report.owner.strip():
        problems.append("report: missing owner")
    if not report.items:
        problems.append("items: at least one review item is required")

    seen_ids: set[str] = set()
    for item in report.items:
        if not item.item_id.strip():
            problems.append("item: missing item ID")
        if item.item_id in seen_ids:
            problems.append(f"item {item.item_id}: duplicate item ID")
        seen_ids.add(item.item_id)
        if item.category not in ALLOWED_CATEGORIES:
            problems.append(f"item {item.item_id}: unsupported category")
        if not item.location.strip():
            problems.append(f"item {item.item_id}: missing location")
        if len(item.evidence.strip()) < 12:
            problems.append(f"item {item.item_id}: evidence is too thin")
        if item.severity not in SEVERITY_SCORES:
            problems.append(f"item {item.item_id}: unsupported severity")
        if item.confidence not in {"low", "medium", "high"}:
            problems.append(f"item {item.item_id}: unsupported confidence")
        if len(item.remediation_hint.strip()) < 12:
            problems.append(f"item {item.item_id}: remediation hint is too thin")
    return problems


def sorted_items(items: tuple[ReviewItem, ...]) -> list[ReviewItem]:
    return sorted(items, key=lambda item: (-SEVERITY_SCORES[item.severity], item.category, item.item_id))


def item_to_public_dict(item: ReviewItem) -> dict[str, str]:
    return {
        "item_id": item.item_id,
        "category": item.category,
        "label": ALLOWED_CATEGORIES[item.category],
        "location": redact(item.location),
        "evidence": redact(item.evidence),
        "severity": item.severity,
        "confidence": item.confidence,
        "remediation_hint": redact(item.remediation_hint),
    }


def render_markdown(report: ReviewReport) -> str:
    lines = [
        f"# Vulnerable-Pattern Review: {redact(report.app_name)}",
        "",
        f"- Owner: {redact(report.owner)}",
        f"- Items: {len(report.items)}",
        "",
    ]
    for item in sorted_items(report.items):
        public = item_to_public_dict(item)
        lines.extend(
            [
                f"## {public['item_id']} - {public['label']}",
                "",
                f"- Location: {public['location']}",
                f"- Severity: {public['severity']}",
                f"- Confidence: {public['confidence']}",
                f"- Evidence: {public['evidence']}",
                f"- Recommended review: {public['remediation_hint']}",
                "",
            ]
        )
    return "\n".join(lines).strip() + "\n"


def write_reports(report: ReviewReport, output_dir: Path) -> tuple[Path, Path]:
    output_dir.mkdir(parents=True, exist_ok=True)
    json_path = output_dir / "vulnerable-pattern-review.json"
    markdown_path = output_dir / "vulnerable-pattern-review.md"
    public_items = [item_to_public_dict(item) for item in sorted_items(report.items)]
    json_path.write_text(
        json.dumps({"app_name": redact(report.app_name), "owner": redact(report.owner), "items": public_items}, indent=2),
        encoding="utf-8",
    )
    markdown_path.write_text(render_markdown(report), encoding="utf-8")
    return json_path, markdown_path


class VulnerablePatternReviewTests(unittest.TestCase):
    def sample_report(self) -> ReviewReport:
        return ReviewReport(
            app_name="Training Notes App",
            owner="web team",
            items=(
                ReviewItem(
                    item_id="WEB-002",
                    category="csrf",
                    location="/account/email POST",
                    evidence="State-changing route accepts a cookie-authenticated request without token evidence.",
                    severity="medium",
                    confidence="high",
                    remediation_hint="Require an anti-CSRF token and verify it before changing the email address.",
                ),
                ReviewItem(
                    item_id="WEB-001",
                    category="xss",
                    location="templates/profile.html",
                    evidence="User display name is rendered through a raw HTML escape hatch. Cookie: session_id=abc123",
                    severity="high",
                    confidence="medium",
                    remediation_hint="Render display names through the template engine's default escaping path.",
                ),
            ),
        )

    def test_validation_accepts_complete_report(self) -> None:
        self.assertEqual(validate_report(self.sample_report()), [])

    def test_validation_rejects_unsupported_category(self) -> None:
        bad = ReviewReport(
            app_name="App",
            owner="Team",
            items=(
                ReviewItem("WEB-003", "exploit", "route", "enough evidence text", "low", "low", "review safely please"),
            ),
        )
        self.assertIn("item WEB-003: unsupported category", validate_report(bad))

    def test_sorting_prioritizes_severity(self) -> None:
        ordered = sorted_items(self.sample_report().items)
        self.assertEqual(ordered[0].item_id, "WEB-001")

    def test_redaction_removes_sensitive_values(self) -> None:
        text = "Authorization: Bearer abc.def Cookie: session_id=secret password=hunter2"
        redacted = redact(text)
        self.assertNotIn("abc.def", redacted)
        self.assertNotIn("hunter2", redacted)
        self.assertIn("[REDACTED]", redacted)

    def test_markdown_report_contains_neutral_review_language(self) -> None:
        markdown = render_markdown(self.sample_report())
        self.assertIn("Recommended review", markdown)
        self.assertIn("Output encoding review", markdown)
        self.assertNotIn("session_id=abc123", markdown)

    def test_write_reports_creates_files(self) -> None:
        output_dir = Path(".verification-temp") / "capstone-review-output"
        if output_dir.exists():
            shutil.rmtree(output_dir)
        json_path, markdown_path = write_reports(self.sample_report(), output_dir)
        self.assertTrue(json_path.exists())
        self.assertTrue(markdown_path.exists())
        self.assertIn("Vulnerable-Pattern Review", markdown_path.read_text(encoding="utf-8"))
        shutil.rmtree(output_dir)


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description="Generate a local vulnerable-pattern review report.")
    parser.add_argument("review_file", type=Path)
    parser.add_argument("--workspace", type=Path, default=Path.cwd())
    parser.add_argument("--output-dir", type=Path, default=Path("review-output"))
    args = parser.parse_args(argv)

    report = load_report(args.review_file, workspace=args.workspace)
    problems = validate_report(report)
    if problems:
        for problem in problems:
            print(f"ERROR: {problem}", file=sys.stderr)
        return 2

    json_path, markdown_path = write_reports(report, args.output_dir)
    print(f"Wrote {json_path}")
    print(f"Wrote {markdown_path}")
    return 0


if __name__ == "__main__":
    if len(sys.argv) == 1:
        unittest.main(argv=[sys.argv[0]])
    else:
        raise SystemExit(main(sys.argv[1:]))
```

In a real project, this tool would live beside code-review procedures and issue templates. In this course, it stays local and fictional so learners practice the defensive workflow without touching unauthorized systems.

## ⚠️ Common Mistakes

- Writing exploit steps instead of remediation-focused evidence.
- Treating a pattern match as proof of a vulnerability.
- Forgetting to redact cookies, bearer tokens, passwords, and API keys.
- Allowing arbitrary category names that make reports inconsistent.
- Sorting only by discovery order instead of severity and review priority.
- Skipping tests for denied, incomplete, and sensitive-data cases.

## 💡 Reminder

A security review report should help the owner fix the issue without leaking secrets or overstating what was proven.

## 🧼 Clean-Code Lens

- Use structured data classes for review items.
- Keep redaction separate from classification and rendering.
- Validate evidence before writing reports.
- Make sorting deterministic so reviews are stable.
- Use local fixtures for tests and never probe a live web app from a beginner tool.

## 🧪 Practice Tasks

1. Add a `ticket_owner` field to each review item.
2. Add a category for safe file-upload review with a neutral label.
3. Write a test for duplicate item IDs.
4. Add a Markdown summary table grouped by category.
5. Create a fictional review JSON file for a notes app with three findings.

## ✅ Knowledge Check

1. Why does this tool read local review notes instead of scanning a website?
2. Why should evidence be specific but redacted?
3. Why are allowed categories useful for team reporting?
4. What does deterministic sorting improve?
5. Why should remediation hints avoid exploit instructions?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  CONSIDER: authorization, defensive review, local fixtures, no probing
END

CHECK 2
BEGIN
  CONSIDER: actionable location, privacy, tokens, cookies, passwords
END

CHECK 3
BEGIN
  CONSIDER: consistency, dashboards, ownership, remediation workflow
END

CHECK 4
BEGIN
  CONSIDER: stable reports, code review diffs, prioritization
END

CHECK 5
BEGIN
  CONSIDER: defensive scope, safe language, fix guidance, no abuse steps
END
```

## 🔗 Resources

- [Python 3.14 `json`](https://docs.python.org/3.14/library/json.html)
- [Python 3.14 `re`](https://docs.python.org/3.14/library/re.html)
- [Python 3.14 `argparse`](https://docs.python.org/3.14/library/argparse.html)
- [Python 3.14 `unittest`](https://docs.python.org/3.14/library/unittest.html)
- [Python 3.14 `pathlib`](https://docs.python.org/3.14/library/pathlib.html)
- [OWASP Secure Code Review Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Secure_Code_Review_Cheat_Sheet.html)
- [OWASP Cross Site Scripting Prevention Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Cross_Site_Scripting_Prevention_Cheat_Sheet.html)
- [OWASP SQL Injection Prevention Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/SQL_Injection_Prevention_Cheat_Sheet.html)

## 🧭 Takeaways

- Defensive pattern review is useful when it is scoped, evidence-based, and redacted.
- Reports should guide remediation without teaching abuse.
- Tests make review tooling more trustworthy and easier to maintain.
