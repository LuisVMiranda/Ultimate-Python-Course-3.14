# Safe Wrapper Script Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Build a safe command wrapper around approved subprocess actions.
- Validate action names, path arguments, working directories, and timeouts.
- Test subprocess behavior with a fake runner.
- Write JSON evidence without leaking secrets or unbounded output.
- Explain when the real subprocess runner should be introduced.

## 🧠 Layman Explanation

The capstone is a guarded service desk for commands. A person asks for one approved action, the desk checks the request, prepares a safe command, sends it to a runner, and writes a short report about what happened.

> Key mental model: a wrapper script should make the safe path easy and the dangerous path unavailable.

## 🌍 Why This Matters

Internal automation often wraps commands for teammates who should not need to remember every flag. A safe wrapper can run tests, format reports, inspect files, or call approved tools. The danger is that a wrapper can become a general-purpose remote control for the machine.

This capstone keeps the command set narrow. It does not accept arbitrary shell text. It uses fake execution in tests, then leaves the real `subprocess.run` runner behind an interchangeable interface.

## 📚 Concept Walkthrough

| Capstone Piece | Responsibility | Safety Review |
|---|---|---|
| `WrapperRequest` | Stores user intent | Is the action allowlisted? |
| `build_command` | Converts intent to arguments | Are arguments structured and bounded? |
| `CommandRunner` | Executes or simulates the process | Can tests avoid real commands? |
| `classify_result` | Turns raw result into status | Are failures understandable? |
| `write_report` | Records evidence | Are secrets and long outputs controlled? |

## 💻 Code Example

```python
from __future__ import annotations

import json
import subprocess
import sys
import unittest
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Protocol


MAX_OUTPUT_CHARS = 300
ALLOWED_ACTIONS = {"python-version", "help-unittest"}
SECRET_WORDS = ("TOKEN", "SECRET", "PASSWORD", "KEY")


@dataclass(frozen=True)
class WrapperRequest:
    action: str
    workspace: Path
    timeout_seconds: float = 5.0


@dataclass(frozen=True)
class CommandSpec:
    args: tuple[str, ...]
    cwd: Path
    timeout_seconds: float


@dataclass(frozen=True)
class RunnerResult:
    returncode: int
    stdout: str
    stderr: str


@dataclass(frozen=True)
class WrapperReport:
    action: str
    status: str
    returncode: int | None
    stdout_preview: str
    stderr_preview: str
    error: str = ""


class CommandRunner(Protocol):
    def run(self, spec: CommandSpec) -> RunnerResult:
        """Run a command spec and return captured output."""


class SubprocessRunner:
    def run(self, spec: CommandSpec) -> RunnerResult:
        try:
            completed = subprocess.run(
                list(spec.args),
                cwd=spec.cwd,
                capture_output=True,
                text=True,
                timeout=spec.timeout_seconds,
                check=False,
            )
        except subprocess.TimeoutExpired:
            return RunnerResult(returncode=124, stdout="", stderr="timeout")
        return RunnerResult(
            returncode=completed.returncode,
            stdout=completed.stdout,
            stderr=completed.stderr,
        )


class FakeRunner:
    def __init__(self, result: RunnerResult) -> None:
        self.result = result
        self.seen_specs: list[CommandSpec] = []

    def run(self, spec: CommandSpec) -> RunnerResult:
        self.seen_specs.append(spec)
        return self.result


def validate_workspace(path: Path) -> Path:
    workspace = path.resolve()
    if not workspace.exists() or not workspace.is_dir():
        raise ValueError("workspace must be an existing directory")
    return workspace


def build_command(request: WrapperRequest) -> CommandSpec:
    action = request.action.strip().lower()
    if action not in ALLOWED_ACTIONS:
        raise ValueError("action is not allowlisted")
    if request.timeout_seconds <= 0 or request.timeout_seconds > 30:
        raise ValueError("timeout must be between 0 and 30 seconds")

    workspace = validate_workspace(request.workspace)
    if action == "python-version":
        args = (sys.executable, "--version")
    else:
        args = (sys.executable, "-m", "unittest", "-h")
    return CommandSpec(args=args, cwd=workspace, timeout_seconds=request.timeout_seconds)


def redact(text: str) -> str:
    clean = text
    for word in SECRET_WORDS:
        clean = clean.replace(word, "<redacted-keyword>")
    if len(clean) > MAX_OUTPUT_CHARS:
        clean = clean[:MAX_OUTPUT_CHARS] + "...<truncated>"
    return clean


def classify_result(result: RunnerResult) -> str:
    if result.returncode == 0:
        return "ok"
    if result.returncode == 124:
        return "timeout"
    if len(result.stdout) + len(result.stderr) > MAX_OUTPUT_CHARS * 2:
        return "too_much_output"
    return "failed"


def run_wrapper(request: WrapperRequest, runner: CommandRunner) -> WrapperReport:
    try:
        spec = build_command(request)
    except ValueError as exc:
        return WrapperReport(
            action=request.action,
            status="blocked",
            returncode=None,
            stdout_preview="",
            stderr_preview="",
            error=str(exc),
        )

    result = runner.run(spec)
    return WrapperReport(
        action=request.action.strip().lower(),
        status=classify_result(result),
        returncode=result.returncode,
        stdout_preview=redact(result.stdout.strip()),
        stderr_preview=redact(result.stderr.strip()),
    )


def write_report(report: WrapperReport, path: Path) -> Path:
    path.write_text(json.dumps(asdict(report), indent=2), encoding="utf-8", newline="\n")
    return path


class SafeWrapperTests(unittest.TestCase):
    def test_runs_allowlisted_action_with_fake_runner(self) -> None:
        runner = FakeRunner(RunnerResult(returncode=0, stdout="Python 3.14.4\n", stderr=""))
        report = run_wrapper(WrapperRequest("python-version", Path.cwd()), runner)

        self.assertEqual(report.status, "ok")
        self.assertEqual(report.returncode, 0)
        self.assertIn("Python", report.stdout_preview)
        self.assertEqual(len(runner.seen_specs), 1)
        self.assertEqual(runner.seen_specs[0].args[0], sys.executable)

    def test_blocks_unknown_action_before_runner_is_called(self) -> None:
        runner = FakeRunner(RunnerResult(returncode=0, stdout="", stderr=""))
        report = run_wrapper(WrapperRequest("delete-everything", Path.cwd()), runner)

        self.assertEqual(report.status, "blocked")
        self.assertEqual(report.returncode, None)
        self.assertEqual(runner.seen_specs, [])

    def test_classifies_timeout_and_redacts_secret_words(self) -> None:
        runner = FakeRunner(
            RunnerResult(returncode=124, stdout="", stderr="TOKEN leaked in simulated stderr")
        )
        report = run_wrapper(WrapperRequest("help-unittest", Path.cwd()), runner)

        self.assertEqual(report.status, "timeout")
        self.assertIn("<redacted-keyword>", report.stderr_preview)
        self.assertNotIn("TOKEN", report.stderr_preview)

    def test_writes_json_report(self) -> None:
        report_path = Path(".verification-temp") / "month09-wrapper-report.json"
        report_path.parent.mkdir(exist_ok=True)
        report = WrapperReport(
            action="python-version",
            status="ok",
            returncode=0,
            stdout_preview="Python 3.14.4",
            stderr_preview="",
        )

        write_report(report, report_path)
        loaded = json.loads(report_path.read_text(encoding="utf-8"))

        self.assertEqual(loaded["status"], "ok")
        self.assertEqual(loaded["action"], "python-version")


if __name__ == "__main__":
    unittest.main()
```

The tests prove the important behavior without running arbitrary external tools. The only real runner is isolated behind `SubprocessRunner`, so a later production script can choose exactly when to use it.

## ⚠️ Common Mistakes

- Accepting arbitrary command text because the wrapper is "internal."
- Testing only successful commands.
- Writing full stdout and stderr to permanent logs.
- Forgetting that timeouts and output limits are part of the public contract.
- Making a wrapper that can run more actions than the team actually needs.

## 💡 Reminder

A safe wrapper is not a smaller shell. It is a narrow tool with reviewed actions.

## 🧼 Clean-Code Lens

- Keep request validation, command building, execution, classification, and reporting separate.
- Use a `Protocol` so tests can inject fake runners.
- Store allowed actions in one obvious place.
- Redact before writing evidence.
- Keep real subprocess execution out of unit tests unless the test explicitly verifies the runner adapter.

## 🧪 Practice Tasks

1. Add an allowlisted action that runs `python -m json.tool --help`.
2. Extend `WrapperRequest` with a `report_path` and validate that it stays inside the workspace.
3. Add a fake-runner test for `too_much_output`.
4. Write a short operator checklist for approving a new wrapper action.
5. Explain why this capstone should not accept raw shell pipelines.

## ✅ Knowledge Check

1. Why does the capstone use a fake runner in tests?
2. What makes `blocked` different from `failed`?
3. Why does `build_command` use `sys.executable`?
4. What should happen before a new wrapper action is added?
5. Why are redacted previews better than full subprocess output in reports?

## 🔑 Answer-Key Pointers

```text
TASKS
BEGIN
  CONSIDER: allowlisted action, fake runner, CommandSpec, WrapperReport
  WATCH: raw shell text, secret stderr, oversized output, invalid workspace
  REVIEW: validation before execution, status classification, redacted JSON evidence
END
```

## 🔗 Resources

- [Official Python 3.14 `subprocess` documentation](https://docs.python.org/3.14/library/subprocess.html)
- [Official Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
- [Official Python 3.14 `json` documentation](https://docs.python.org/3.14/library/json.html)
- [Official Python 3.14 `dataclasses` documentation](https://docs.python.org/3.14/library/dataclasses.html)

## 🧭 Takeaways

- Wrapper scripts should narrow subprocess power, not expose arbitrary command execution.
- Fake runners make dangerous and rare subprocess paths testable.
- Redacted JSON evidence helps teams debug automation without leaking sensitive details.
