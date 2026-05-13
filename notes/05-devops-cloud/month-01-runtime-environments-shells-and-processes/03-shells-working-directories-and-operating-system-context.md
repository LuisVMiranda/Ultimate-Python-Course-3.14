# Shells, Working Directories, And Operating-System Context

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain how shells, working directories, and environment variables affect Python programs.
- Collect selected operating-system context safely.
- Redact sensitive environment-variable values.
- Recognize common cross-platform differences.
- Prepare diagnostic output for local support and CI runs.

## 🧠 Layman Explanation

A shell is the front desk that starts your program. It hands the program a current folder, a list of settings, and access to commands it knows how to find. Python does not float above the operating system; it inherits many details from whoever started it.

If a command works in one terminal but fails in CI, the front desk changed.

> Key mental model: the shell starts the trip, but Python still needs to check the map it was handed.

## 🌍 Why This Matters

DevOps work often happens at the boundary between Python and the operating system. You may need to explain why a deployment script cannot find a tool, why a configuration variable is missing, or why a path works on Linux but fails on Windows.

This lesson uses the DevOps and Cloud Agent for shell context, the Cybersecurity Agent for environment-variable privacy, the Testing and Quality Agent for deterministic reporting, and the Performance Agent for bounded diagnostics.

## 📚 Concept Walkthrough

| Context Fact | Why It Matters | Safer Reporting Habit |
|---|---|---|
| Current working directory | Relative paths start here | Report the folder name or project-relative path |
| PATH | Tool discovery depends on it | Report whether required tools are found, not the full PATH |
| SHELL / COMSPEC | Indicates likely shell family | Report the variable name and executable name |
| HOME / USERPROFILE | Often reveals usernames | Avoid printing full values |
| CI | Indicates automated pipeline context | Report present or absent |

Environment variables are text settings, but they may contain secrets. Names like `TOKEN`, `KEY`, `PASSWORD`, and `SECRET` should be treated carefully even if you only planned to debug locally.

## 💻 Code Example

```python
from __future__ import annotations

import json
import os
import shutil
from dataclasses import asdict, dataclass
from pathlib import Path


SENSITIVE_WORDS = ("TOKEN", "KEY", "SECRET", "PASSWORD", "CREDENTIAL")


@dataclass(frozen=True)
class EnvironmentFact:
    name: str
    status: str
    display_value: str


def redact_environment_value(name: str, value: str | None) -> EnvironmentFact:
    if value is None:
        return EnvironmentFact(name=name, status="missing", display_value="<missing>")
    upper_name = name.upper()
    if any(word in upper_name for word in SENSITIVE_WORDS):
        return EnvironmentFact(name=name, status="redacted", display_value="<redacted>")
    if name.upper() in {"PATH"}:
        return EnvironmentFact(name=name, status="present", display_value="<present>")
    return EnvironmentFact(name=name, status="present", display_value=value[:40])


def collect_shell_context(required_tools: tuple[str, ...]) -> dict[str, object]:
    shell_name = Path(os.environ.get("SHELL") or os.environ.get("COMSPEC") or "").name
    tool_status = {tool: shutil.which(tool) is not None for tool in required_tools}
    facts = [
        redact_environment_value("PATH", os.environ.get("PATH")),
        redact_environment_value("CI", os.environ.get("CI")),
        redact_environment_value("API_TOKEN", os.environ.get("API_TOKEN")),
    ]
    return {
        "working_directory": Path.cwd().name or str(Path.cwd()),
        "shell": shell_name or "<unknown>",
        "tools": tool_status,
        "environment": [asdict(fact) for fact in facts],
    }


def main() -> None:
    report = collect_shell_context(("python", "git"))
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
```

This script does not print the full `PATH`. It reports whether required tools are discoverable, which is usually the question you actually need answered.

## ⚠️ Common Mistakes

- Dumping all environment variables into CI logs.
- Assuming `HOME` exists on Windows or `USERPROFILE` exists on Linux.
- Using relative paths without checking the working directory.
- Treating a missing command as a Python bug instead of a PATH or installation problem.
- Printing full `PATH` values when a yes/no tool check would answer the question.

## 💡 Reminder

Environment-variable names can be safe to inspect, but values often need redaction.

## 🧼 Clean-Code Lens

- Keep a small allowlist of variables to inspect.
- Redact by name before formatting output.
- Use `shutil.which()` for tool discovery instead of trying commands blindly.
- Keep diagnostics bounded and predictable.
- Return data structures from collectors so tests can inspect behavior.

## 🧪 Practice Tasks

1. Add `VIRTUAL_ENV` to the inspected environment-variable list and redact it to only the folder name.
2. Add a required tool named `pip` and report whether it is discoverable.
3. Change the code so unknown shell names display `<not detected>`.
4. Write a test idea for `redact_environment_value("DB_PASSWORD", "secret")`.
5. Explain why a CI log is a risky place to print environment values.

## ✅ Knowledge Check

1. What does the current working directory affect?
2. Why is `PATH` important for command discovery?
3. Why should secret-like environment variables be redacted by default?
4. Why is `shutil.which()` safer than running a command just to see whether it exists?
5. What is one Windows/Linux environment difference a beginner should remember?

## 🔑 Answer-Key Pointers

```text
TASKS
BEGIN
  CONSIDER: cwd, PATH, shell, environment variables, tool discovery
  WATCH: secret values, full home paths, platform assumptions
  REVIEW: allowlist, redaction, bounded output, shutil.which
END
```

## 🔗 Resources

- [Official Python 3.14 `os` documentation](https://docs.python.org/3.14/library/os.html)
- [Official Python 3.14 `shutil.which` documentation](https://docs.python.org/3.14/library/shutil.html#shutil.which)
- [Official Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)

## 🧭 Takeaways

- Shells and services hand Python a starting context.
- Tool discovery should answer whether a tool is available, not expose every PATH detail.
- Environment diagnostics must treat secrets as a normal risk, not an edge case.
