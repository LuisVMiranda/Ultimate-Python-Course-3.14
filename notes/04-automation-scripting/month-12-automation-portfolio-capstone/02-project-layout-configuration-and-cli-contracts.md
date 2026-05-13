# Project Layout, Configuration, And CLI Contracts

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Design a small project layout for an automation toolkit.
- Parse a command-line contract with `argparse`.
- Validate workspace and output paths before work begins.
- Represent configuration with a dataclass.
- Avoid ambiguous modes and surprising defaults.

## 🧠 Layman Explanation

A command-line interface is the front desk for your tool. It asks for the right information, rejects unsafe requests, and explains how the tool should be used. A good project layout is the storage room behind that desk: everything has a place, so teammates can find it.

> Key mental model: a CLI contract turns "run this script somehow" into "run this tool the same safe way every time."

## 🌍 Why This Matters

Many automation failures happen before the main logic runs. Someone passes the wrong folder, forgets the output path, uses a destructive mode accidentally, or cannot find the generated report. A clear CLI contract prevents those failures by making choices explicit.

Python 3.14 keeps `argparse` as the standard-library baseline for basic command-line applications. Its parser can define arguments, generate help, reject invalid values, and support newer help behavior such as colored output and suggestions where appropriate.

## 📚 Concept Walkthrough

| CLI Piece | Purpose | Safety Decision |
|---|---|---|
| `--workspace` | folder to inspect | must exist and must not be filesystem root |
| `--output` | folder for evidence | created by the tool after validation |
| `--mode` | `dry-run` or `apply` | defaults to `dry-run` |
| `--operator` | human responsible for the run | stored as a simple display name |
| `--limit` | scan cap | prevents huge accidental walks |

## 💻 Code Example

```python
from __future__ import annotations

import argparse
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class ToolkitConfig:
    workspace: Path
    output: Path
    mode: str
    operator: str
    limit: int


def validate_workspace(path: Path) -> Path:
    resolved = path.resolve()
    if not resolved.exists():
        raise ValueError("workspace does not exist")
    if not resolved.is_dir():
        raise ValueError("workspace must be a directory")
    if resolved.anchor == str(resolved):
        raise ValueError("refusing filesystem root as workspace")
    return resolved


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="workflow-toolkit",
        description="Plan and apply safe generated-report cleanup inside one workspace.",
    )
    parser.add_argument("--workspace", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--mode", choices=("dry-run", "apply"), default="dry-run")
    parser.add_argument("--operator", required=True)
    parser.add_argument("--limit", type=int, default=200)
    return parser


def parse_config(arguments: list[str]) -> ToolkitConfig:
    namespace = build_parser().parse_args(arguments)
    if namespace.limit < 1 or namespace.limit > 10_000:
        raise ValueError("limit must be between 1 and 10000")
    operator = namespace.operator.strip()
    if not operator:
        raise ValueError("operator must not be blank")
    workspace = validate_workspace(namespace.workspace)
    output = namespace.output.resolve()
    return ToolkitConfig(
        workspace=workspace,
        output=output,
        mode=namespace.mode,
        operator=operator,
        limit=namespace.limit,
    )


def main() -> None:
    demo_workspace = Path(".")
    config = parse_config(
        [
            "--workspace",
            str(demo_workspace),
            "--output",
            ".verification-temp/month12-output",
            "--operator",
            "Course Learner",
            "--limit",
            "50",
        ]
    )
    print(f"{config.mode} by {config.operator} in {config.workspace.name}")


if __name__ == "__main__":
    main()
```

The example parses from a list so tests can call `parse_config()` without depending on the real terminal.

## ⚠️ Common Mistakes

- Making `apply` the default mode.
- Accepting a blank operator name.
- Allowing a filesystem root as the workspace.
- Using string paths throughout the program instead of `Path` objects.
- Mixing parsing, scanning, deleting, and reporting inside one large `main()` function.

## 💡 Reminder

The CLI should reject unclear or dangerous inputs before the toolkit scans files or writes reports.

## 🧼 Clean-Code Lens

- Keep parser construction separate from configuration validation.
- Store validated settings in a frozen dataclass.
- Use `choices` for mode values instead of handwritten string checks.
- Keep numeric limits bounded.
- Make defaults conservative and easy to explain.

## 🧪 Practice Tasks

1. Add a `--report-name` argument with a safe default.
2. Add a rule that refuses operator names longer than 80 characters.
3. Add a `--include-suffix` option with `action="append"`.
4. Write a unit test for an invalid `--limit 0`.
5. Draft the `workflow-toolkit --help` usage text a teammate should see.

## ✅ Knowledge Check

1. Why should `dry-run` be the default mode?
2. What does `argparse` do before your business logic runs?
3. Why does `parse_config()` accept a list of strings?
4. Why should the workspace be resolved early?
5. What problem does a bounded `--limit` solve?

## 🔑 Answer-Key Pointers

```text
TASKS
BEGIN
  CONSIDER: argparse, choices, Path, frozen config, conservative defaults
  WATCH: blank operator, root workspace, unbounded limit, apply default
  REVIEW: parser, validation, testable parse_config
END
```

## 🔗 Resources

- [Official Python 3.14 `argparse` documentation](https://docs.python.org/3.14/library/argparse.html)
- [Official Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)
- [Official Python 3.14 `dataclasses` documentation](https://docs.python.org/3.14/library/dataclasses.html)

## 🧭 Takeaways

- A CLI contract is part of the toolkit's safety design.
- `argparse` keeps basic command parsing standard-library-first and testable.
- Validated configuration should be explicit, conservative, and reusable.
