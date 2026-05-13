# Interpreters, Virtual Environments, And Python Startup

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain the difference between a Python installation, interpreter executable, and virtual environment.
- Detect whether code is running inside a virtual environment.
- Report interpreter details in a support-friendly format.
- Avoid common startup assumptions that break in CI or production.
- Build a small interpreter report function.

## 🧠 Layman Explanation

Think of the Python interpreter as the actual worker doing the job, while a virtual environment is that worker's dedicated toolbox. Two projects can use the same kind of worker but carry different toolboxes.

When a script starts, DevOps engineers care about which worker and toolbox were used. A bug can appear because the wrong executable ran, the wrong dependencies were visible, or a service started outside the intended virtual environment.

> Key mental model: "Python" is not one thing on a machine; it is a specific executable running with a specific startup context.

## 🌍 Why This Matters

In real teams, the same project may run locally, in CI, inside a container, and on a server. Each place can have a different:

- Python executable path;
- Python version;
- virtual-environment prefix;
- command-line arguments;
- module search path;
- current working directory;
- startup command.

This lesson applies the DevOps and Cloud Agent for interpreter diagnostics, the Cybersecurity Agent for path redaction, and the Testing and Quality Agent for reportable behavior.

## 📚 Concept Walkthrough

| Term | Meaning | Professional Check |
|---|---|---|
| Python installation | Python files installed on the machine | Is Python 3.14 available where this runs? |
| Interpreter executable | The `python` program currently executing code | Does `sys.executable` match the expected runtime? |
| Virtual environment | Isolated project environment with its own prefix | Does `sys.prefix` differ from `sys.base_prefix`? |
| Startup arguments | Arguments used to start the process | Are flags and script names what the operator expected? |
| Module search path | Places Python checks for imports | Is the project importing from the intended folder? |

Python 3.14 remains explicit about these runtime facts through the standard library. The safest teaching pattern is to inspect them directly and report only what is useful.

## 💻 Code Example

```python
from __future__ import annotations

import json
import platform
import sys
from dataclasses import asdict, dataclass
from pathlib import Path


@dataclass(frozen=True)
class InterpreterReport:
    version: str
    implementation: str
    executable: str
    prefix: str
    base_prefix: str
    virtual_environment_active: bool
    startup_argument_count: int


def display_path(path_text: str) -> str:
    path = Path(path_text)
    if not path_text:
        return "<empty>"
    return f".../{path.name}"


def build_interpreter_report(argv: list[str]) -> InterpreterReport:
    return InterpreterReport(
        version=platform.python_version(),
        implementation=platform.python_implementation(),
        executable=display_path(sys.executable),
        prefix=display_path(sys.prefix),
        base_prefix=display_path(sys.base_prefix),
        virtual_environment_active=sys.prefix != sys.base_prefix,
        startup_argument_count=len(argv),
    )


def main() -> None:
    report = build_interpreter_report(sys.argv)
    print(json.dumps(asdict(report), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
```

Notice that the function accepts `argv` as data instead of reading `sys.argv` everywhere. That makes the code easier to test and helps learners separate process input from report formatting.

## ⚠️ Common Mistakes

- Assuming the `python` command in a terminal is the same interpreter used by a service or CI job.
- Reporting full interpreter paths in public logs without considering usernames or internal folder names.
- Checking only `platform.python_version()` and ignoring the executable.
- Treating virtual environments as magic instead of inspecting `sys.prefix`.
- Hiding startup arguments inside global reads that are hard to test.

## 💡 Reminder

When debugging interpreter issues, ask "which executable is running this process?" before asking "which Python versions are installed?"

## 🧼 Clean-Code Lens

- Keep path-display policy in one helper.
- Pass startup arguments into functions instead of reading global state repeatedly.
- Report virtual-environment status as a clear boolean.
- Use dataclasses for structured report records.
- Avoid logging full `sys.path` unless you have a private support channel and a clear need.

## 🧪 Practice Tasks

1. Add a `major_minor` field such as `3.14`.
2. Add a `started_from_module` boolean that checks whether `argv[0] == "-m"`.
3. Change `display_path()` so empty values return `<not provided>`.
4. Write a test idea for `virtual_environment_active`.
5. Explain why a service may use a different interpreter than your terminal.

## ✅ Knowledge Check

1. What is the difference between a Python installation and `sys.executable`?
2. Why does a virtual environment change `sys.prefix`?
3. Why should support reports avoid full paths by default?
4. Why is dependency visibility often tied to the active interpreter?
5. What makes passing `argv` into a function better for testing?

## 🔑 Answer-Key Pointers

```text
TASKS
BEGIN
  CONSIDER: executable, version, prefix, base_prefix, argv
  WATCH: terminal assumptions, full path leaks, hidden globals
  REVIEW: virtual environment check, display path policy, testability
END
```

## 🔗 Resources

- [Official Python 3.14 `sys` documentation](https://docs.python.org/3.14/library/sys.html)
- [Official Python 3.14 virtual environments tutorial](https://docs.python.org/3.14/tutorial/venv.html)
- [Official Python 3.14 `platform` documentation](https://docs.python.org/3.14/library/platform.html)

## 🧭 Takeaways

- A Python process is tied to one concrete executable and startup context.
- Virtual-environment status is inspectable, not guesswork.
- Support reports should be useful, structured, and privacy-aware.
