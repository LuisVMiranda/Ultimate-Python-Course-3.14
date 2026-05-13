# 04 - Report Generation, CLI, and Review Artifacts

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Convert evidence records into safe JSON and Markdown reports.
- Validate report output paths before writing files.
- Build a small `argparse` command-line interface.
- Use neutral finding language that supports remediation.
- Explain why generated artifacts belong outside source folders.

## 🧠 Layman Explanation

A report is the handoff from your tool to a human reviewer. It should be clear enough to act on and careful enough not to create a new leak.

The CLI is the front door. It should make safe usage obvious.

> Mental model: reports are evidence summaries, not data dumps.

## 🌍 Why This Matters

Security automation is only useful when people can understand its output. A portfolio reviewer should see that the learner can produce artifacts a team would actually use: structured JSON for automation and Markdown for humans.

## 📚 Concept Walkthrough

| Artifact | Audience | Safety Requirement |
|---|---|---|
| JSON report | Tools and tests | Redacted fields and stable keys |
| Markdown report | Human reviewers | Clear summary and neutral language |
| CLI output | Terminal user | Short status, no secrets |
| Report folder | Project workspace | Must stay inside approved root |

## 💻 Code Example

```python
from __future__ import annotations

import argparse
import json
from dataclasses import asdict, dataclass
from pathlib import Path


@dataclass(frozen=True)
class Finding:
    finding_id: str
    severity: str
    message: str
    evidence_path: str


def ensure_inside(root: Path, candidate: Path) -> Path:
    resolved_root = root.resolve()
    resolved_candidate = candidate.resolve()
    if resolved_candidate != resolved_root and resolved_root not in resolved_candidate.parents:
        raise ValueError("report path must stay inside approved root")
    return resolved_candidate


def write_review_artifacts(report_root: Path, project_id: str, findings: list[Finding]) -> tuple[Path, Path]:
    output_dir = ensure_inside(report_root, report_root / project_id)
    output_dir.mkdir(parents=True, exist_ok=True)
    json_path = output_dir / "review-report.json"
    md_path = output_dir / "review-report.md"
    payload = {
        "project_id": project_id,
        "finding_count": len(findings),
        "findings": [asdict(item) for item in findings],
    }
    json_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    lines = [
        f"# Defensive Review Report: {project_id}",
        "",
        f"- Findings: {len(findings)}",
        "- Scope: local fictional fixtures only",
        "",
    ]
    for item in findings:
        lines.extend(
            [
                f"## {item.finding_id}: {item.severity.upper()}",
                "",
                f"- Message: {item.message}",
                f"- Evidence path: `{item.evidence_path}`",
                "",
            ]
        )
    md_path.write_text("\n".join(lines), encoding="utf-8")
    return json_path, md_path


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Write a local defensive review report.",
        suggest_on_error=True,
    )
    parser.add_argument("--project-id", required=True)
    parser.add_argument("--report-root", type=Path, required=True)
    return parser


def run_cli(argv: list[str]) -> int:
    args = build_parser().parse_args(argv)
    findings = [
        Finding("FND-001", "review", "Secret-like text was redacted before reporting.", "fixtures/sample.log")
    ]
    json_path, md_path = write_review_artifacts(args.report_root, args.project_id, findings)
    print(f"wrote {json_path.name} and {md_path.name}")
    return 0


if __name__ == "__main__":
    demo_root = Path.cwd() / ".verification-temp" / "month12-report-demo" / "reports"
    raise SystemExit(run_cli(["--project-id", "CAP-SEC-1201", "--report-root", str(demo_root)]))
```

Python 3.14 adds helpful `argparse` behavior such as `suggest_on_error`; use it when it improves learner-facing CLI feedback.

## ⚠️ Common Mistakes

- Printing full findings with raw secrets to the terminal.
- Writing reports to arbitrary absolute paths.
- Using alarming language before confirming scope.
- Producing only Markdown and no structured output.
- Producing only JSON and no human explanation.

## 💡 Reminder

A report should help the next person decide what to review, not force them to reverse-engineer your script.

## 🧼 Clean-Code Lens

- Keep report writing separate from analysis.
- Give JSON stable keys.
- Use neutral severity labels.
- Keep terminal output short.
- Validate report paths before creating folders.

## 🧪 Practice Tasks

1. Add a `generated_at` field to the JSON payload.
2. Add a Markdown section for "Limitations."
3. Add a CLI option for `--markdown-only`.
4. Write a test that checks the report path cannot escape.
5. Change severity values to a fixed allowlist.

## ✅ Knowledge Check

1. Why does the tool produce both JSON and Markdown?
2. What should the terminal output avoid?
3. Why should report paths be validated?
4. How does `argparse` help safe CLI usage?
5. Why is neutral finding language important?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: automation, human review, stable artifacts
END

QUESTION 2
BEGIN
  CONSIDER: raw secrets, private data, noisy evidence
END

QUESTION 3
BEGIN
  CONSIDER: approved root, accidental overwrite, path escape
END

QUESTION 4
BEGIN
  CONSIDER: required options, help text, typed paths
END

QUESTION 5
BEGIN
  CONSIDER: remediation, professionalism, no panic language
END
```

## 🔗 Resources

- [Python 3.14 `argparse`](https://docs.python.org/3.14/library/argparse.html)
- [Python 3.14 `json`](https://docs.python.org/3.14/library/json.html)
- [Python 3.14 `pathlib`](https://docs.python.org/3.14/library/pathlib.html)
- [OWASP Application Security Verification Standard](https://owasp.org/www-project-application-security-verification-standard/)

## 🧭 Takeaways

- Reports are part of the product.
- CLI design affects safety and usability.
- Structured and human-readable outputs serve different needs.
- Output boundaries matter as much as input boundaries.

