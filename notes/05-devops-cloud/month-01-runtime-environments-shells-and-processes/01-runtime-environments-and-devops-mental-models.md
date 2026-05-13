# Runtime Environments And DevOps Mental Models

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain what a runtime environment means in plain language.
- Separate Python facts, operating-system facts, and project facts.
- Collect a small set of diagnostic facts with safe Python APIs.
- Identify which facts are useful for DevOps support work.
- Avoid exposing private machine details in shared reports.

## 🧠 Layman Explanation

A Python program is like a worker arriving at a job site. The worker has tools, a badge, a current room, and rules from the building. If something fails, a support engineer needs to know which worker showed up, where they stood, and what rules surrounded them.

The runtime environment is that job site. It includes the Python interpreter, operating system, current folder, environment variables, installed tools, permissions, and process settings.

> Key mental model: a DevOps diagnostic does not start by guessing; it starts by naming the room the program is standing in.

## 🌍 Why This Matters

Many production problems are not caused by complicated code. They are caused by code running in a different place than the developer assumed:

- the wrong Python interpreter runs the script;
- a virtual environment is not active;
- the working directory is different in CI;
- an environment variable is missing;
- a PATH entry points to another tool version;
- the service user lacks filesystem permission;
- a command times out on a slower machine.

This lesson uses the DevOps and Cloud Agent for runtime context, the Cybersecurity Agent for private machine data, and the Proofreading and Learning Experience Agent for beginner-friendly language.

## 📚 Concept Walkthrough

| Runtime Layer | Plain Meaning | Useful Diagnostic Question |
|---|---|---|
| Python interpreter | The actual Python executable running your code | Which Python version and executable are active? |
| Operating system | Windows, Linux, macOS, or another host platform | Which platform rules affect paths and commands? |
| Process | The currently running program instance | What arguments, working directory, and exit behavior apply? |
| Environment variables | Text settings inherited from the shell, service, or CI job | Which expected settings are present, and which values must be redacted? |
| Project workspace | The folder the tool is allowed to inspect | Is the tool running inside the intended project? |

Good diagnostics are selective. They collect enough facts to explain behavior, but not so much that they expose secrets or create noise.

## 💻 Code Example

```python
from __future__ import annotations

import json
import platform
import sys
from dataclasses import asdict, dataclass
from pathlib import Path


@dataclass(frozen=True)
class RuntimeSnapshot:
    python_version: str
    executable_name: str
    implementation: str
    platform_name: str
    working_directory_name: str
    in_virtual_environment: bool


def collect_runtime_snapshot() -> RuntimeSnapshot:
    return RuntimeSnapshot(
        python_version=platform.python_version(),
        executable_name=Path(sys.executable).name,
        implementation=platform.python_implementation(),
        platform_name=platform.system() or "unknown",
        working_directory_name=Path.cwd().name or str(Path.cwd()),
        in_virtual_environment=sys.prefix != sys.base_prefix,
    )


def main() -> None:
    snapshot = collect_runtime_snapshot()
    print(json.dumps(asdict(snapshot), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
```

This example deliberately reports the executable name and working-directory name, not the full absolute path. Full local paths can reveal usernames, customer names, project names, and internal folder structure.

## ⚠️ Common Mistakes

- Treating "it works on my machine" as evidence instead of a missing diagnostic.
- Printing every environment variable to debug one missing setting.
- Assuming Windows and Linux paths behave the same.
- Confusing the Python version installed on the machine with the Python executable actually running the script.
- Sharing absolute paths, usernames, or private repository names in public issue reports.

## 💡 Reminder

Start diagnostics with facts that explain behavior: Python version, executable, platform, working directory, and virtual-environment status.

## 🧼 Clean-Code Lens

- Put collected facts in a small dataclass.
- Use `pathlib.Path` for path facts instead of string slicing.
- Prefer allowlisted fields over dumping every possible machine detail.
- Redact or shorten private paths before sharing output.
- Keep collection separate from printing so tests can call the collector directly.

## 🧪 Practice Tasks

1. Add a `machine_architecture` field using `platform.machine()`.
2. Add a `python_prefix_name` field that reports only `Path(sys.prefix).name`.
3. Change the output so it prints a one-line summary before the JSON.
4. Explain which field would help diagnose an inactive virtual environment.
5. Write down one field you should not include in a public report and why.

## ✅ Knowledge Check

1. What does "runtime environment" mean in a Python support situation?
2. Why is `sys.executable` more precise than saying "Python is installed"?
3. Why can full absolute paths be sensitive?
4. What does `sys.prefix != sys.base_prefix` usually indicate?
5. Why should diagnostic collection be separate from output formatting?

## 🔑 Answer-Key Pointers

```text
TASKS
BEGIN
  CONSIDER: interpreter, operating system, process, workspace, privacy
  WATCH: full paths, usernames, project names, secret dumps
  REVIEW: sys.executable, platform, sys.prefix, Path.cwd
END
```

## 🔗 Resources

- [Official Python 3.14 `sys` documentation](https://docs.python.org/3.14/library/sys.html)
- [Official Python 3.14 `platform` documentation](https://docs.python.org/3.14/library/platform.html)
- [Official Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)

## 🧭 Takeaways

- Runtime environment means the concrete context surrounding a running Python program.
- DevOps diagnostics should collect useful facts without dumping private machine data.
- A small, testable snapshot is better than an uncontrolled wall of output.
