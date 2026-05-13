# CLI Entry-Point Mental Models

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain what a command-line entry point does in everyday language.
- Distinguish `python -m package`, direct script execution, and installed console commands.
- Read a simple `[project.scripts]` table without confusing it with shell scripts.
- Spot entry-point choices that make packages harder to install, test, or support.

## 🧠 Layman Explanation

A command-line entry point is like a labeled front door for your package. The package may contain many rooms, but the installed command tells the operating system which door to open when a user types a short command.

> Key mental model: an entry point is not the whole program; it is a small, named bridge from an installed command to a Python callable.

When a package declares `ticket-report = "ticket_reporter.cli:main"`, it is saying: create a command named `ticket-report`, import `ticket_reporter.cli`, find `main`, call it, and use its return value as the process result.

## 🌍 Why This Matters

Many useful Python projects are not libraries that other developers import. They are tools people run from terminals, scheduled jobs, CI workflows, or local automation folders. Packaging those tools cleanly means teammates can install one command instead of remembering long paths such as `python C:\Users\Someone\Desktop\scripts\final_v7.py`.

Professional CLI packaging also reduces support problems. A clear entry point makes the command easier to document, test, version, and uninstall.

## 📚 Concept Walkthrough

| Way To Run Code | What The User Types | Best For | Risk |
|---|---|---|---|
| Direct file | `python path/to/tool.py` | Early experiments | Breaks when moved or imported. |
| Module mode | `python -m package` | Package-aware local runs | Requires import path to be correct. |
| Console script | `ticket-report` | Installed tools | Requires correct packaging metadata. |
| GUI script | Desktop-style launch | Graphical apps on Windows | Not suitable for normal terminal output. |

The packaging metadata names the command. The Python code still decides what the command actually does.

## 💻 Code Example

This example reads a small `pyproject.toml` string and explains the command mapping. It does not install anything.

```python
from __future__ import annotations

import re
import tomllib
from dataclasses import dataclass


SAMPLE_PYPROJECT = """
[project]
name = "ticket-reporter"
version = "0.1.0"

[project.scripts]
ticket-report = "ticket_reporter.cli:main"
"""

COMMAND_RE = re.compile(r"^[a-z0-9][a-z0-9._-]*$")
OBJECT_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_.]*:[A-Za-z_][A-Za-z0-9_]*$")


@dataclass(frozen=True)
class ScriptMapping:
    command: str
    target: str

    @property
    def module_name(self) -> str:
        return self.target.split(":", 1)[0]

    @property
    def object_name(self) -> str:
        return self.target.split(":", 1)[1]


def read_script_mappings(text: str) -> list[ScriptMapping]:
    data = tomllib.loads(text)
    project = data.get("project", {})
    scripts = project.get("scripts", {})
    if not isinstance(scripts, dict):
        return []
    return [ScriptMapping(command=str(name), target=str(target)) for name, target in scripts.items()]


def validate_mapping(mapping: ScriptMapping) -> list[str]:
    issues: list[str] = []
    if not COMMAND_RE.fullmatch(mapping.command):
        issues.append(f"Command name is not shell-friendly: {mapping.command}")
    if not OBJECT_RE.fullmatch(mapping.target):
        issues.append(f"Target must look like package.module:function: {mapping.target}")
    return issues


def explain_mapping(mapping: ScriptMapping) -> str:
    return (
        f"Install command '{mapping.command}' so it imports "
        f"'{mapping.module_name}' and calls '{mapping.object_name}()'."
    )


def main() -> None:
    for mapping in read_script_mappings(SAMPLE_PYPROJECT):
        print(explain_mapping(mapping))
        issues = validate_mapping(mapping)
        print("status: valid" if not issues else f"issues: {issues}")


if __name__ == "__main__":
    main()
```

## ⚠️ Common Mistakes

- Thinking `[project.scripts]` stores shell commands. It stores Python object references.
- Pointing the entry point at code that performs work during import.
- Using command names that are too generic, such as `run` or `tool`.
- Assuming a console script exists before the package is installed.
- Mixing GUI-style startup with terminal output on Windows.

## 💡 Reminder

Design the entry point as a doorway, not as the whole house. Keep heavy work behind a small callable.

## 🧼 Clean-Code Lens

- Give commands specific names that match the package purpose.
- Point entry points at a small `main()` or `cli()` callable.
- Avoid import-time side effects, file writes, or network calls.
- Keep metadata review separate from installation or publishing.

## 🧪 Practice Tasks

1. Change the command name to `ticket-summary` and explain whether it is clearer.
2. Add a second script mapping for a fictional `ticket-clean` command.
3. Add a validation rule that rejects uppercase command names.
4. Write a short note explaining why the example does not call `pip`.

## ✅ Knowledge Check

1. What does `[project.scripts]` create after installation?
2. Why should an entry point target a callable instead of a large script body?
3. What is the difference between a command name and an import module name?
4. Why is `python -m package` useful before learning installed commands?
5. Why is a local metadata check safer than installing during every lesson example?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  COMPARE: command purpose, user memory, package name
  DECIDE: clearer if it names the report action
END

TASK 2
BEGIN
  ADD: project scripts key
  MAP: command to package.module:function
END

TASK 3
BEGIN
  CHECK: command equals lowercase form
  REPORT: issue if different
END

TASK 4
BEGIN
  EXPLAIN: metadata review only
  AVOID: installation side effects, network, environment mutation
END
```

## 🔗 Resources

- [Official Python 3.14 `__main__` documentation](https://docs.python.org/3.14/library/__main__.html)
- [Python Packaging User Guide: Writing your pyproject.toml](https://packaging.python.org/en/latest/guides/writing-pyproject-toml/)
- [PyPA Entry points specification](https://packaging.python.org/en/latest/specifications/entry-points/)

## 🧭 Takeaways

- Entry points connect installed command names to Python callables.
- `[project.scripts]` is packaging metadata, not a shell script body.
- Clean CLIs keep startup small and import-safe.
- Learners should understand the command bridge before building release artifacts.

