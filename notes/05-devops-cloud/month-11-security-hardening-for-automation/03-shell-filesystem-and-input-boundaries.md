# Shell, Filesystem, and Input Boundaries

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why shell commands and filesystem paths are high-risk automation boundaries.
- Validate command plans before execution.
- Keep output paths inside an approved workspace.
- Write tests for rejected input.

## 🧠 Layman Explanation

Running a shell command from Python is like handing instructions to another worker. If the instructions are vague or mixed with user text, the worker might do more than you intended.

Filesystem paths have a similar problem. A path that looks harmless can point outside the project if it uses `..`, absolute paths, symlinks, or a confusing current working directory.

> Key mental model: never let untrusted text decide what command runs or where automation writes.

## 🌍 Why This Matters

DevOps automation frequently calls tools: test runners, build commands, deployment helpers, compression utilities, and platform CLIs. It also writes reports, bundles, manifests, logs, and generated configs.

Professional hardening keeps these boundaries explicit. Use argument lists, allowlisted commands, timeouts, minimal environments, resolved paths, and dry-run output.

## 📚 Concept Walkthrough

| Boundary | Risk | Control |
|---|---|---|
| Command name | Running the wrong executable | Allowlist known commands |
| Command argument | Injection or unexpected mode | Validate each argument |
| Shell string | Shell metacharacters change behavior | Prefer argument lists and `shell=False` |
| Output path | Overwrite or escape project folder | Resolve and check containment |
| Timeout | Hung child process | Set a reasonable deadline |

## 💻 Code Example

```python
from __future__ import annotations

import json
import shlex
import unittest
from dataclasses import dataclass
from pathlib import Path


ALLOWED_COMMANDS = {"python", "pytest", "ruff"}
BLOCKED_TOKENS = {";", "&&", "||", "|", "`", "$(", ">", "<"}


@dataclass(frozen=True)
class CommandPlan:
    command: str
    args: tuple[str, ...]
    timeout_seconds: int
    working_dir: Path


def contains_shell_syntax(value: str) -> bool:
    return any(token in value for token in BLOCKED_TOKENS)


def validate_command(plan: CommandPlan, workspace: Path) -> list[str]:
    errors: list[str] = []
    if plan.command not in ALLOWED_COMMANDS:
        errors.append(f"command not allowlisted: {plan.command}")
    for arg in plan.args:
        if contains_shell_syntax(arg):
            errors.append(f"argument contains shell syntax: {arg}")
    if plan.timeout_seconds < 1 or plan.timeout_seconds > 120:
        errors.append("timeout must be between 1 and 120 seconds")
    resolved_workspace = workspace.resolve()
    resolved_working_dir = plan.working_dir.resolve()
    if resolved_working_dir != resolved_workspace and resolved_workspace not in resolved_working_dir.parents:
        errors.append("working directory must stay inside workspace")
    return errors


def safe_output_path(workspace: Path, requested: str) -> Path:
    if contains_shell_syntax(requested):
        raise ValueError("output path contains shell syntax")
    target = (workspace / requested).resolve()
    root = workspace.resolve()
    if target != root and root not in target.parents:
        raise ValueError("output path escapes workspace")
    return target


def render_dry_run(plan: CommandPlan, workspace: Path) -> str:
    errors = validate_command(plan, workspace)
    if errors:
        return json.dumps({"status": "blocked", "errors": errors}, indent=2, sort_keys=True)
    command_line = " ".join(shlex.quote(part) for part in (plan.command, *plan.args))
    return json.dumps(
        {
            "status": "approved-for-review",
            "command": command_line,
            "working_dir": str(plan.working_dir),
            "timeout_seconds": plan.timeout_seconds,
        },
        indent=2,
        sort_keys=True,
    )


class BoundaryTests(unittest.TestCase):
    def setUp(self) -> None:
        self.workspace = Path(".verification-temp/month11-boundaries").resolve()
        self.workspace.mkdir(parents=True, exist_ok=True)

    def test_blocks_unlisted_command(self) -> None:
        plan = CommandPlan("curl", ("https://example.com",), 10, self.workspace)
        self.assertIn("command not allowlisted: curl", validate_command(plan, self.workspace))

    def test_blocks_shell_syntax_in_argument(self) -> None:
        plan = CommandPlan("python", ("script.py; rm -rf data",), 10, self.workspace)
        errors = validate_command(plan, self.workspace)
        self.assertTrue(any("shell syntax" in error for error in errors))

    def test_output_path_must_stay_inside_workspace(self) -> None:
        with self.assertRaises(ValueError):
            safe_output_path(self.workspace, "../outside/report.json")

    def test_valid_plan_renders_dry_run(self) -> None:
        plan = CommandPlan("python", ("-m", "unittest"), 30, self.workspace)
        report = json.loads(render_dry_run(plan, self.workspace))
        self.assertEqual(report["status"], "approved-for-review")


if __name__ == "__main__":
    unittest.main()
```

This lesson does not run a child process. It focuses on the safer step before execution: proving the plan is narrow enough for a human or CI job to review.

## ⚠️ Common Mistakes

- Building command strings with f-strings and user-provided values.
- Using `shell=True` because it made one command easier.
- Checking for `..` text instead of resolving the final path.
- Letting generated reports overwrite input fixtures.
- Forgetting timeouts because the test command usually finishes quickly.

## 💡 Reminder

Validate command names, arguments, working directories, and output paths before any subprocess call is possible.

## 🧼 Clean-Code Lens

- Represent commands as data before execution.
- Keep allowlists small and reviewable.
- Return errors as a list so tests can inspect exact failures.
- Resolve paths once and compare against the approved workspace.
- Render dry-run output in a deterministic format.

## 🧪 Practice Tasks

1. Add an allowlisted `python -m compileall` command plan.
2. Add a rule that blocks absolute output paths.
3. Add `max_output_bytes` to `CommandPlan`.
4. Add a test for a nested valid output path.
5. Add a Markdown dry-run renderer for operator review.

## ✅ Knowledge Check

1. Why are argument lists safer than shell command strings?
2. Why does the example resolve paths before checking containment?
3. What does a timeout protect against?
4. Why should command validation happen before execution?
5. Which function protects generated output paths?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: shell parsing, argument list, resolved path, workspace boundary
  CONSIDER: timeout, dry-run, validate_command, safe_output_path
  WATCH: do not pass untrusted text into shell=True
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: subprocess](https://docs.python.org/3.14/library/subprocess.html)
- [Official Python 3.14 documentation: pathlib](https://docs.python.org/3.14/library/pathlib.html)
- [Official Python 3.14 documentation: shlex](https://docs.python.org/3.14/library/shlex.html)

## 🧭 Takeaways

- Shell and filesystem boundaries deserve explicit validation.
- Dry-run command plans make risky behavior visible before execution.
- Path containment should use resolved paths, not string guesses.
