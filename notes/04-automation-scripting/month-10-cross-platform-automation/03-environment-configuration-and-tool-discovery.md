# Environment Configuration And Tool Discovery

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Read environment configuration without leaking values.
- Validate boolean and folder settings consistently.
- Discover optional tools with `shutil.which()`.
- Use `sys.executable` when a script needs the current Python interpreter.
- Explain why hard-coded executable names break cross-platform automation.

## 🧠 Layman Explanation

Environment variables are sticky notes the operating system gives your program. Tool discovery is asking, "Is this tool actually on this machine?" before trying to use it.

> Key mental model: configuration should be read, validated, and summarized without exposing secrets.

## 🌍 Why This Matters

Windows, Linux, CI systems, and developer laptops often store configuration differently. One machine might have `python`, another might require `py`, and a virtual environment may use a different interpreter path. A portable automation tool should avoid guessing.

It should also avoid printing environment values into logs, especially when names suggest tokens, passwords, or private paths.

## 📚 Concept Walkthrough

| Need | Standard-Library Tool | Professional Habit |
|---|---|---|
| Current Python | `sys.executable` | Use the interpreter already running the script. |
| Optional external tool | `shutil.which()` | Check before building a workflow step. |
| Environment value | `os.environ.get()` | Validate and avoid logging secret values. |
| Boolean flag | Custom parser | Accept a small set of clear values. |
| Cache folder | `Path` plus validation | Keep generated files in an explicit folder. |

## 💻 Code Example

This example loads a tiny configuration object and produces a safe summary for logs.

```python
from __future__ import annotations

import os
import shutil
import sys
from dataclasses import dataclass
from pathlib import Path


TRUE_VALUES = {"1", "true", "yes", "on"}
FALSE_VALUES = {"0", "false", "no", "off"}
SECRET_MARKERS = ("TOKEN", "SECRET", "PASSWORD", "KEY")


@dataclass(frozen=True)
class UtilityConfig:
    cache_dir: Path
    dry_run: bool
    python_executable: Path
    git_executable: Path | None


def parse_bool(value: str | None, default: bool = True) -> bool:
    if value is None or value.strip() == "":
        return default
    normalized = value.strip().lower()
    if normalized in TRUE_VALUES:
        return True
    if normalized in FALSE_VALUES:
        return False
    raise ValueError(f"invalid boolean value: {value!r}")


def load_config(env: dict[str, str] | None = None) -> UtilityConfig:
    source = os.environ if env is None else env
    cache_value = source.get("AUTOMATION_CACHE_DIR", ".verification-temp/month10-cache")
    cache_dir = Path(cache_value).expanduser()
    dry_run = parse_bool(source.get("AUTOMATION_DRY_RUN"), default=True)
    return UtilityConfig(
        cache_dir=cache_dir,
        dry_run=dry_run,
        python_executable=Path(sys.executable),
        git_executable=Path(found) if (found := shutil.which("git")) else None,
    )


def safe_environment_summary(env: dict[str, str]) -> list[str]:
    summary: list[str] = []
    for name in sorted(env):
        if any(marker in name.upper() for marker in SECRET_MARKERS):
            summary.append(f"{name}=<redacted>")
        else:
            summary.append(f"{name}=<present>")
    return summary


if __name__ == "__main__":
    config = load_config({"AUTOMATION_DRY_RUN": "yes"})
    print(f"dry_run={config.dry_run}")
    print(f"python={config.python_executable.name}")
    print(f"git_available={config.git_executable is not None}")
    print(safe_environment_summary({"API_TOKEN": "abc", "AUTOMATION_DRY_RUN": "yes"}))
```

The program checks for `git`, but it does not require it. Optional tools should produce clear capability decisions instead of crashing deep inside a workflow.

## ⚠️ Common Mistakes

- Hard-coding `python`, `python3`, or `py` instead of using `sys.executable`.
- Printing environment variable values while debugging.
- Treating every non-empty boolean string as `True`.
- Failing only after a missing tool is needed.
- Letting cache folders default to unclear machine-specific locations.

## 💡 Reminder

Read configuration once, validate it, and pass a structured config object into the rest of the tool.

## 🧼 Clean-Code Lens

- Keep environment parsing separate from business logic.
- Accept a small vocabulary for booleans.
- Use `shutil.which()` for optional external tools.
- Redact secret-looking environment entries.
- Let tests pass fake environment dictionaries.

## 🧪 Practice Tasks

1. Add `AUTOMATION_REPORT_DIR` and validate that it is not empty.
2. Add tests for `"maybe"` and empty boolean values.
3. Change the safe summary so it also redacts names containing `PRIVATE`.
4. Add a capability flag for an optional `tar` executable.
5. Explain why scripts should not require a developer to edit source code for configuration.

## ✅ Knowledge Check

1. Why is `sys.executable` safer than assuming `python` is on `PATH`?
2. What does `shutil.which()` tell a script?
3. Why should environment values be summarized rather than printed directly?
4. What makes boolean environment parsing surprisingly risky?
5. Why is a structured config object easier to test than scattered `os.environ` reads?

## 🔑 Answer-Key Pointers

```text
CHECKS
BEGIN
  CONSIDER: current interpreter, optional executable discovery, redaction, boolean vocabulary
  WATCH: leaked env values, hard-coded tools, hidden globals
END
```

## 🔗 Resources

- [Official Python 3.14 `os.environ` documentation](https://docs.python.org/3.14/library/os.html#os.environ)
- [Official Python 3.14 `shutil.which` documentation](https://docs.python.org/3.14/library/shutil.html#shutil.which)
- [Official Python 3.14 `sys.executable` documentation](https://docs.python.org/3.14/library/sys.html#sys.executable)

## 🧭 Takeaways

- Portable automation discovers tools instead of assuming them.
- Environment configuration needs validation and redaction.
- `sys.executable` keeps Python subprocesses tied to the current interpreter.
