# Environments, Working Directories, And Secrets

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain how child processes inherit working directories and environment variables.
- Create a minimal environment mapping for a child command.
- Redact secret-looking values before writing reports.
- Validate working directories before execution.

## 🧠 Layman Explanation

A child process does not start in an empty room. It can inherit the folder, settings, and secret notes from the Python process that launched it. If you do not choose those things, the operating system and current process choose them for you.

> Key mental model: a child process should receive only the folder and environment it needs for the job.

## 🌍 Why This Matters

Environment variables often contain tokens, API keys, proxy settings, database URLs, and feature flags. Working directories decide which files relative paths can read or write. A wrapper that inherits everything by default may accidentally give a harmless command access to sensitive configuration.

Good automation is explicit:

- choose `cwd`;
- pass a small `env` mapping when possible;
- never log raw environment values;
- keep generated reports inside a known workspace;
- treat path and secret handling as part of the subprocess boundary.

## 📚 Concept Walkthrough

| Boundary | Risk | Professional Habit |
|---|---|---|
| `cwd` | Command reads or writes in the wrong folder | Resolve and validate a workspace |
| `env` | Child sees secrets it does not need | Pass a minimal mapping |
| `PATH` | Unexpected executable may be found | Prefer full executable paths for high-risk tools |
| Reports | Logs expose tokens or home folders | Redact and summarize |
| Relative paths | Meaning changes by folder | Resolve before use |

## 💻 Code Example

```python
from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path


SECRET_WORDS = ("TOKEN", "SECRET", "PASSWORD", "KEY")


def validate_workspace(path: Path) -> Path:
    workspace = path.resolve()
    if not workspace.exists() or not workspace.is_dir():
        raise ValueError("workspace must be an existing directory")
    return workspace


def build_child_environment(extra: dict[str, str] | None = None) -> dict[str, str]:
    env = {
        "PYTHONUTF8": "1",
        "PYTHONIOENCODING": "utf-8",
    }
    if extra:
        for name, value in extra.items():
            if not name.replace("_", "").isalnum():
                raise ValueError(f"invalid environment variable name: {name}")
            env[name] = value
    return env


def redact_environment(env: dict[str, str]) -> dict[str, str]:
    redacted: dict[str, str] = {}
    for name, value in env.items():
        if any(word in name.upper() for word in SECRET_WORDS):
            redacted[name] = "<redacted>"
        else:
            redacted[name] = value
    return redacted


def run_cwd_probe(workspace: Path) -> str:
    safe_workspace = validate_workspace(workspace)
    env = build_child_environment({"COURSE_MODE": "subprocess"})
    completed = subprocess.run(
        [sys.executable, "-c", "import os; print(os.getcwd()); print(os.getenv('COURSE_MODE'))"],
        cwd=safe_workspace,
        env=env,
        capture_output=True,
        text=True,
        timeout=5,
        check=False,
    )
    if completed.returncode != 0:
        raise RuntimeError(completed.stderr.strip() or "child command failed")
    return completed.stdout.strip()


if __name__ == "__main__":
    print(redact_environment({"API_TOKEN": "abc123", "COURSE_MODE": "demo"}))
    print(run_cwd_probe(Path.cwd()).splitlines()[-1])
```

This example intentionally passes a small environment instead of copying `os.environ`. In real tools, you may need selected inherited values, but selection should be deliberate.

## ⚠️ Common Mistakes

- Logging `os.environ` during debugging.
- Assuming a child process starts in the same folder on every machine.
- Passing secrets as command-line arguments where process lists or logs may show them.
- Forgetting that `env` replaces the inherited environment when provided.
- Letting relative output paths escape the intended workspace.

## 💡 Reminder

The environment is configuration, and sometimes secret configuration. Treat it as private input.

## 🧼 Clean-Code Lens

- Validate `cwd` before running a command.
- Build environment mappings in one small function.
- Redact by key name before reporting.
- Avoid putting tokens in command arguments.
- Prefer workspace-local output paths for generated evidence.

## 🧪 Practice Tasks

1. Add `LANG` or another safe display-only variable to the child environment.
2. Extend redaction to hide values longer than 80 characters.
3. Write a validator that keeps output files inside the workspace.
4. Explain why secrets should usually enter through environment or secure config, not command arguments.

## ✅ Knowledge Check

1. What does `cwd` control for a child process?
2. What happens when you pass an `env` mapping to `subprocess.run`?
3. Why is logging environment variables dangerous?
4. Why are command-line arguments a poor place for secrets?
5. How can relative paths create confusing automation bugs?

## 🔑 Answer-Key Pointers

```text
TASKS
BEGIN
  CONSIDER: cwd, env mapping, inherited settings, redaction
  WATCH: API_TOKEN, PASSWORD, relative paths, report leakage
  REVIEW: minimal environment, workspace validation, safe reports
END
```

## 🔗 Resources

- [Official Python 3.14 `subprocess` environment documentation](https://docs.python.org/3.14/library/subprocess.html#frequently-used-arguments)
- [Official Python 3.14 `os.environ` documentation](https://docs.python.org/3.14/library/os.html#os.environ)
- [Official Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)

## 🧭 Takeaways

- Child processes can inherit more context than they need.
- Working directory and environment choices are security and reliability decisions.
- Reports should summarize process context without exposing secrets.
