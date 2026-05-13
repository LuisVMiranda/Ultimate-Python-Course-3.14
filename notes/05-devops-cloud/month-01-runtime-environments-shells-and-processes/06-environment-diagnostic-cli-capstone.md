# Environment Diagnostic CLI Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Assemble runtime, shell, environment, and process checks into one CLI.
- Use safe defaults for privacy, timeouts, and output limits.
- Produce text and JSON reports for support workflows.
- Test redaction, process classification, and report structure.
- Explain capstone tradeoffs in portfolio-ready language.

## 🧠 Layman Explanation

The capstone is a compact inspection kit. It does not fix the machine. It tells a support engineer what kind of machine, interpreter, shell context, and process behavior they are dealing with.

That is valuable because many operational problems become easier once the facts are named safely.

> Key mental model: the diagnostic CLI is a flashlight, not a remote-control panel. It observes carefully before anything changes.

## 🌍 Why This Matters

Professional DevOps tools often begin as diagnostics. A junior engineer may be asked to collect evidence from a failing CI job, a developer laptop, a staging server, or a container. The best first tool is usually read-only, bounded, and easy to share.

This capstone uses the DevOps and Cloud Agent for operational usefulness, the Cybersecurity Agent for secret and path safety, the Testing and Quality Agent for unit tests, the Performance and Concurrency Agent for process timeouts and output limits, and the Proofreading Agent for clear beginner explanations.

## 📚 Concept Walkthrough

| Capstone Requirement | Implementation Habit | Evidence In Report |
|---|---|---|
| Read-only diagnostics | No file mutation and no destructive commands | Runtime and environment facts only |
| Privacy by default | Redact secret-like variables and shorten paths | `<redacted>` and folder names |
| Bounded process checks | Allowlisted command, timeout, output preview | `ok`, `failed`, or `timeout` status |
| CLI contract | `--format`, `--env`, `--run-process-check` | Predictable invocation |
| Testability | Pure helpers and injectable command runner | Unit tests for risky branches |

The capstone intentionally avoids cloud providers and containers. It prepares learners to debug the local runtime before adding more layers.

## 💻 Code Example

```python
from __future__ import annotations

import argparse
import json
import os
import platform
import subprocess
import sys
import unittest
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Callable


SENSITIVE_WORDS = ("TOKEN", "KEY", "SECRET", "PASSWORD", "CREDENTIAL")
MAX_OUTPUT = 160


@dataclass(frozen=True)
class ProcessResult:
    name: str
    status: str
    return_code: int | None
    output_preview: str


@dataclass(frozen=True)
class DiagnosticReport:
    python_version: str
    executable_name: str
    implementation: str
    platform_name: str
    working_directory: str
    virtual_environment_active: bool
    environment: dict[str, str]
    process_checks: list[ProcessResult]


Runner = Callable[[list[str], float], subprocess.CompletedProcess[str]]


def redact(name: str, value: str | None) -> str:
    if value is None:
        return "<missing>"
    if any(word in name.upper() for word in SENSITIVE_WORDS):
        return "<redacted>"
    if name.upper() == "PATH":
        return "<present>"
    return value[:60]


def preview(text: str, limit: int = MAX_OUTPUT) -> str:
    clean = " ".join(text.split())
    if len(clean) <= limit:
        return clean
    return clean[:limit] + "...<truncated>"


def default_runner(command: list[str], timeout_seconds: float) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        command,
        check=False,
        capture_output=True,
        text=True,
        timeout=timeout_seconds,
    )


def run_python_check(runner: Runner = default_runner, timeout_seconds: float = 3.0) -> ProcessResult:
    try:
        completed = runner([sys.executable, "--version"], timeout_seconds)
    except subprocess.TimeoutExpired:
        return ProcessResult("python-version", "timeout", None, "<timed out>")

    output = completed.stdout or completed.stderr
    return ProcessResult(
        name="python-version",
        status="ok" if completed.returncode == 0 else "failed",
        return_code=completed.returncode,
        output_preview=preview(output),
    )


def build_report(
    variable_names: tuple[str, ...],
    include_process_check: bool,
    runner: Runner = default_runner,
) -> DiagnosticReport:
    environment = {name: redact(name, os.environ.get(name)) for name in variable_names}
    checks = [run_python_check(runner)] if include_process_check else []
    return DiagnosticReport(
        python_version=platform.python_version(),
        executable_name=Path(sys.executable).name,
        implementation=platform.python_implementation(),
        platform_name=platform.system() or "unknown",
        working_directory=Path.cwd().name or str(Path.cwd()),
        virtual_environment_active=sys.prefix != sys.base_prefix,
        environment=environment,
        process_checks=checks,
    )


def format_text(report: DiagnosticReport) -> str:
    lines = [
        f"Python: {report.python_version}",
        f"Executable: {report.executable_name}",
        f"Implementation: {report.implementation}",
        f"Platform: {report.platform_name}",
        f"Working directory: {report.working_directory}",
        f"Virtual environment active: {report.virtual_environment_active}",
    ]
    for name, value in sorted(report.environment.items()):
        lines.append(f"Env {name}: {value}")
    for check in report.process_checks:
        lines.append(
            f"Check {check.name}: {check.status} "
            f"return_code={check.return_code} output={check.output_preview}"
        )
    return "\n".join(lines)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Create a safe DevOps environment diagnostic report.")
    parser.add_argument("--format", choices=("text", "json"), default="text")
    parser.add_argument("--env", action="append", default=[], help="Environment variable name to inspect.")
    parser.add_argument("--run-process-check", action="store_true", help="Run the allowlisted Python version check.")
    parser.add_argument("--self-test", action="store_true", help="Run the built-in capstone tests.")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.self_test:
        result = unittest.TextTestRunner(verbosity=2).run(
            unittest.defaultTestLoader.loadTestsFromTestCase(DiagnosticCliTests)
        )
        return 0 if result.wasSuccessful() else 1

    report = build_report(tuple(args.env), args.run_process_check)
    if args.format == "json":
        print(json.dumps(asdict(report), indent=2, sort_keys=True))
    else:
        print(format_text(report))
    return 0


class DiagnosticCliTests(unittest.TestCase):
    def test_redacts_secret_like_names(self) -> None:
        self.assertEqual(redact("API_TOKEN", "abc123"), "<redacted>")

    def test_reports_missing_environment_variable(self) -> None:
        self.assertEqual(redact("NOT_DEFINED_EXAMPLE", None), "<missing>")

    def test_preview_truncates_long_output(self) -> None:
        self.assertIn("<truncated>", preview("x" * 300, limit=20))

    def test_process_check_classifies_success(self) -> None:
        def fake_runner(command: list[str], timeout_seconds: float) -> subprocess.CompletedProcess[str]:
            return subprocess.CompletedProcess(command, 0, stdout="Python 3.14.4\n", stderr="")

        result = run_python_check(fake_runner)
        self.assertEqual(result.status, "ok")
        self.assertEqual(result.return_code, 0)

    def test_report_includes_requested_environment_names(self) -> None:
        report = build_report(("MISSING_FOR_TEST",), include_process_check=False)
        self.assertEqual(report.environment["MISSING_FOR_TEST"], "<missing>")
        self.assertEqual(report.process_checks, [])


if __name__ == "__main__":
    raise SystemExit(main())
```

Run the capstone with text output first, then JSON when another tool needs to read it:

```text
python diagnostic_cli.py --env CI --env API_TOKEN --run-process-check
python diagnostic_cli.py --format json --env CI
python diagnostic_cli.py --self-test
```

## ⚠️ Common Mistakes

- Expanding the tool into a remote executor before the read-only diagnostic is trustworthy.
- Accepting arbitrary commands from CLI flags.
- Writing full environment values into JSON because "only automation reads it."
- Letting tests depend on the exact host operating system.
- Forgetting that support artifacts may be pasted into tickets, chats, or public repositories.

## 💡 Reminder

A strong first DevOps portfolio tool is boring in the right way: read-only, bounded, privacy-aware, and easy to test.

## 🧼 Clean-Code Lens

- Keep subprocess execution behind an injectable runner.
- Keep secret redaction independent from output formatting.
- Keep CLI options narrow and explicit.
- Use built-in tests to prove the riskiest logic.
- Prefer `asdict()` for simple dataclass JSON output, but review fields before sharing reports.

## 🧪 Practice Tasks

1. Add a `--env PATH` example to the README and confirm it reports `<present>`.
2. Add a `status_counts()` helper that counts process-check statuses.
3. Add a fake timeout test for `run_python_check()`.
4. Add a `--no-color` placeholder flag and explain why stable text output matters in CI.
5. Write a portfolio paragraph describing what this tool does and what it intentionally refuses to do.

## ✅ Knowledge Check

1. Why does the capstone use an allowlisted process check?
2. Why is the runner injectable in `run_python_check()`?
3. Why does JSON output still need redaction?
4. What does the `--self-test` option prove?
5. Why is read-only behavior a good starting point for DevOps automation?

## 🔑 Answer-Key Pointers

```text
TASKS
BEGIN
  CONSIDER: read-only report, redaction, allowlisted command, timeout, tests
  WATCH: arbitrary commands, private JSON, host-specific assertions
  REVIEW: CLI contract, fake runner, status classification, portfolio scope
END
```

## 🔗 Resources

- [Official Python 3.14 `argparse` documentation](https://docs.python.org/3.14/library/argparse.html)
- [Official Python 3.14 `subprocess` documentation](https://docs.python.org/3.14/library/subprocess.html)
- [Official Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
- [Official Python 3.14 `json` documentation](https://docs.python.org/3.14/library/json.html)
- [Official Python 3.14 `os` documentation](https://docs.python.org/3.14/library/os.html)

## 🧭 Takeaways

- The Month 01 DevOps capstone collects useful runtime facts without changing the machine.
- Safe diagnostics use redaction, bounded output, allowlisted process checks, and tests.
- Understanding local runtime context prepares learners for containers, CI, and cloud automation later.
