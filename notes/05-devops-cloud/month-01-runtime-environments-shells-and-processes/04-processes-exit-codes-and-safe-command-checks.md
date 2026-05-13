# Processes, Exit Codes, And Safe Command Checks

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain what a subprocess is and why DevOps tools use them carefully.
- Run a controlled command without using arbitrary shell strings.
- Interpret exit codes, timeouts, and captured output.
- Limit process output for safer diagnostics.
- Build a reusable command-check result.

## 🧠 Layman Explanation

A subprocess is a helper program your Python script asks to do a separate job. It is like calling another technician into the room. That can be useful, but you must be clear about who you are calling, what you hand them, and how long you will wait.

In DevOps, uncontrolled process calls can become security problems, reliability problems, or performance problems.

> Key mental model: starting another process is crossing a boundary, so treat the command, inputs, output, and timeout as a contract.

## 🌍 Why This Matters

DevOps scripts often call tools: `python --version`, `git status`, `docker ps`, cloud CLIs, package managers, or health-check commands. A professional script must avoid:

- building command strings from user input;
- using the shell when it is not needed;
- waiting forever for a stuck command;
- storing unlimited stdout or stderr;
- treating every nonzero exit code the same;
- leaking secret command output.

This lesson uses the DevOps and Cloud Agent for process boundaries, the Cybersecurity Agent for shell-injection and output privacy, the Testing and Quality Agent for result classification, and the Performance and Concurrency Agent for timeout and output limits.

## 📚 Concept Walkthrough

| Process Concept | Meaning | Safe Habit |
|---|---|---|
| Argument list | Command and arguments as separate list items | Prefer `["python", "--version"]` style |
| Shell string | Text interpreted by a shell | Avoid unless the shell itself is the intended tool |
| Exit code | Number that says success or failure category | Classify and report clearly |
| Timeout | Maximum time to wait | Set one for diagnostics |
| Captured output | Text from stdout and stderr | Truncate before storing or sharing |

Python's `subprocess.run()` supports argument lists, timeouts, output capture, and text decoding. Those features are enough for many beginner DevOps diagnostics.

## 💻 Code Example

```python
from __future__ import annotations

import subprocess
import sys
from dataclasses import dataclass


MAX_OUTPUT = 200


@dataclass(frozen=True)
class CommandCheck:
    name: str
    status: str
    return_code: int | None
    output_preview: str


def preview(text: str, limit: int = MAX_OUTPUT) -> str:
    clean = " ".join(text.split())
    if len(clean) <= limit:
        return clean
    return clean[:limit] + "...<truncated>"


def run_python_version_check(timeout_seconds: float = 3.0) -> CommandCheck:
    command = [sys.executable, "--version"]
    try:
        completed = subprocess.run(
            command,
            check=False,
            capture_output=True,
            text=True,
            timeout=timeout_seconds,
        )
    except subprocess.TimeoutExpired:
        return CommandCheck(
            name="python-version",
            status="timeout",
            return_code=None,
            output_preview="<timed out>",
        )

    combined_output = completed.stdout or completed.stderr
    status = "ok" if completed.returncode == 0 else "failed"
    return CommandCheck(
        name="python-version",
        status=status,
        return_code=completed.returncode,
        output_preview=preview(combined_output),
    )


def main() -> None:
    check = run_python_version_check()
    print(f"{check.name}: {check.status} ({check.return_code}) {check.output_preview}")


if __name__ == "__main__":
    main()
```

This example uses `sys.executable` so the helper process asks the same Python interpreter for its version. It also avoids `shell=True`, sets a timeout, and truncates captured output.

## ⚠️ Common Mistakes

- Concatenating user input into command strings.
- Using `shell=True` because it feels shorter.
- Forgetting timeouts on commands that may hang.
- Capturing huge outputs into memory without limits.
- Assuming stdout always contains the message you need.
- Ignoring stderr even when a tool writes useful version output there.

## 💡 Reminder

Use argument lists for ordinary subprocess calls. A list keeps each argument separate and avoids unnecessary shell interpretation.

## 🧼 Clean-Code Lens

- Wrap command results in a small dataclass.
- Give each diagnostic command a clear name.
- Use fixed, allowlisted commands for beginner diagnostic tools.
- Truncate output before writing logs or JSON reports.
- Return structured statuses such as `ok`, `failed`, and `timeout`.

## 🧪 Practice Tasks

1. Add a `duration_category` field that reports `quick`, `slow`, or `timeout`.
2. Change `MAX_OUTPUT` to 80 and observe the preview behavior.
3. Add a fake `CommandCheck` for a missing optional tool.
4. Explain why `[sys.executable, "--version"]` is safer than a shell string.
5. Write a test idea for the `preview()` function.

## ✅ Knowledge Check

1. What is a subprocess?
2. Why are argument lists safer than shell command strings?
3. What does an exit code communicate?
4. Why should diagnostic commands use timeouts?
5. Why can captured output become a privacy or memory problem?

## 🔑 Answer-Key Pointers

```text
TASKS
BEGIN
  CONSIDER: subprocess boundary, argument list, exit code, timeout, output limit
  WATCH: shell=True, user-built command strings, unlimited output
  REVIEW: status classification, preview truncation, safe command source
END
```

## 🔗 Resources

- [Official Python 3.14 `subprocess` documentation](https://docs.python.org/3.14/library/subprocess.html)
- [Official Python 3.14 `sys` documentation](https://docs.python.org/3.14/library/sys.html)
- [Official Python 3.14 `dataclasses` documentation](https://docs.python.org/3.14/library/dataclasses.html)

## 🧭 Takeaways

- A subprocess is useful but crosses a serious boundary.
- Safe process checks use fixed commands, argument lists, timeouts, and bounded output.
- Exit-code and timeout handling should be explicit enough for support reports.
