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