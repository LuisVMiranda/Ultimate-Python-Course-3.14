# Building An Environment Diagnostic CLI

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Design a small diagnostic CLI with `argparse`.
- Produce text and JSON output from the same collected facts.
- Redact sensitive environment-variable values.
- Keep command checks optional and bounded.
- Test report-building logic without depending on a specific machine.

## 🧠 Layman Explanation

A diagnostic CLI is like a checklist a support engineer can ask a computer to fill out. The checklist should be consistent: the same questions, the same labels, and the same safe handling of private answers.

The CLI should not improvise every time it runs. It should gather facts, classify them, and format them predictably.

> Key mental model: a good support CLI turns machine confusion into a small, reviewable report.

## 🌍 Why This Matters

Before cloud automation gets complicated, teams need dependable local and CI diagnostics. A small environment report can answer questions like:

- Which Python executable ran this job?
- Is the virtual environment active?
- Which platform is this?
- Is CI detected?
- Are required tools discoverable?
- Did a controlled Python process check pass?

This lesson uses the DevOps and Cloud Agent for CLI design, the Testing and Quality Agent for testable report construction, the Cybersecurity Agent for redaction, and the Performance Agent for bounded command checks.

## 📚 Concept Walkthrough

| CLI Part | Responsibility | Why It Helps |
|---|---|---|
| Parser | Defines flags and choices | Prevents unclear command usage |
| Collector | Reads runtime and environment facts | Keeps behavior reusable |
| Redactor | Hides sensitive values | Protects secrets in logs |
| Formatter | Produces text or JSON | Supports humans and automation |
| Tests | Verify report shape and redaction | Prevents support regressions |

The key design choice is separation. Collection, redaction, formatting, and argument parsing should be separate enough that each can be tested.

## 💻 Code Example

```python
from __future__ import annotations

import argparse
import json
import os
import platform
import sys
from dataclasses import asdict, dataclass
from pathlib import Path


SENSITIVE_WORDS = ("TOKEN", "KEY", "SECRET", "PASSWORD")


@dataclass(frozen=True)
class DiagnosticReport:
    python_version: str
    executable_name: str
    platform_name: str
    working_directory: str
    virtual_environment_active: bool
    environment: dict[str, str]


def redact(name: str, value: str | None) -> str:
    if value is None:
        return "<missing>"
    if any(word in name.upper() for word in SENSITIVE_WORDS):
        return "<redacted>"
    return value[:60]


def build_report(variable_names: tuple[str, ...]) -> DiagnosticReport:
    environment = {name: redact(name, os.environ.get(name)) for name in variable_names}
    return DiagnosticReport(
        python_version=platform.python_version(),
        executable_name=Path(sys.executable).name,
        platform_name=platform.system() or "unknown",
        working_directory=Path.cwd().name or str(Path.cwd()),
        virtual_environment_active=sys.prefix != sys.base_prefix,
        environment=environment,
    )


def format_text(report: DiagnosticReport) -> str:
    lines = [
        f"Python: {report.python_version}",
        f"Executable: {report.executable_name}",
        f"Platform: {report.platform_name}",
        f"Working directory: {report.working_directory}",
        f"Virtual environment active: {report.virtual_environment_active}",
    ]
    for name, value in sorted(report.environment.items()):
        lines.append(f"Env {name}: {value}")
    return "\n".join(lines)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Create a safe environment diagnostic report.")
    parser.add_argument("--format", choices=("text", "json"), default="text")
    parser.add_argument("--env", action="append", default=[], help="Environment variable name to inspect.")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    report = build_report(tuple(args.env))
    if args.format == "json":
        print(json.dumps(asdict(report), indent=2, sort_keys=True))
    else:
        print(format_text(report))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
```

This CLI lets the operator choose which environment variables to inspect. It still redacts names that look sensitive.

## ⚠️ Common Mistakes

- Parsing arguments inside every helper function.
- Printing directly from collectors, which makes tests harder.
- Accepting arbitrary commands as CLI arguments in a beginner diagnostic tool.
- Forgetting that JSON output may be saved and shared.
- Treating a missing environment variable as a crash instead of a reportable fact.

## 💡 Reminder

Diagnostics need stable contracts. Humans read the text output; automation can read the JSON output.

## 🧼 Clean-Code Lens

- Keep `main()` small: parse, collect, format, return.
- Use `choices=` in `argparse` for controlled option values.
- Redact before formatting.
- Return an integer exit code from `main()`.
- Build data first, then decide how to display it.

## 🧪 Practice Tasks

1. Add a `--include-ci` flag that always includes the `CI` environment variable.
2. Add a `--show-cwd-full` flag, but explain why it should default to false.
3. Add a `format_json()` helper instead of formatting JSON inside `main()`.
4. Write a test idea for `redact("API_KEY", "abc123")`.
5. Explain why `choices=("text", "json")` improves CLI reliability.

## ✅ Knowledge Check

1. What is the role of `argparse` in a diagnostic CLI?
2. Why should collection and formatting be separate?
3. Why should a diagnostic CLI redact before writing JSON?
4. What does returning `0` from `main()` usually mean?
5. Why is an allowlisted output format safer than accepting any string?

## 🔑 Answer-Key Pointers

```text
TASKS
BEGIN
  CONSIDER: argparse, collector, formatter, redaction, exit code
  WATCH: direct prints in collectors, unbounded values, arbitrary command flags
  REVIEW: choices, JSON shape, testable helpers
END
```

## 🔗 Resources

- [Official Python 3.14 `argparse` documentation](https://docs.python.org/3.14/library/argparse.html)
- [Official Python 3.14 `json` documentation](https://docs.python.org/3.14/library/json.html)
- [Official Python 3.14 `os` documentation](https://docs.python.org/3.14/library/os.html)
- [Official Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)

## 🧭 Takeaways

- A diagnostic CLI should have a small, stable command contract.
- Text output supports humans; JSON output supports automation.
- Redaction and testability are part of the design, not cleanup at the end.
