# Running Controlled Commands With `subprocess.run`

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Use `subprocess.run` for controlled one-shot commands.
- Capture standard output and standard error safely.
- Interpret return codes without guessing.
- Use explicit timeouts and text mode.

## 🧠 Layman Explanation

`subprocess.run` is like sending a worker to do one task and waiting at the desk until the worker returns. You hand the worker a precise checklist, wait for completion, then read a receipt that says whether the task succeeded and what it printed.

> Key mental model: `subprocess.run` is for one command you can start, wait for, and review.

## 🌍 Why This Matters

Many team scripts need to call a known tool and make a decision from the result. Examples include running a test command, asking another Python module for a version, converting a file, or checking whether a repository has pending changes.

The professional difference is that you do not just "run a command." You define:

- the exact executable;
- the exact argument list;
- whether output is captured;
- whether non-zero return codes raise exceptions;
- the maximum runtime;
- the working directory.

## 📚 Concept Walkthrough

| `subprocess.run` Choice | Meaning | Good Default |
|---|---|---|
| `args` | Program and arguments | Use a list or tuple |
| `capture_output` | Save stdout and stderr | Use when output must be reviewed |
| `text` | Decode output to strings | Use for human-readable output |
| `timeout` | Maximum wait in seconds | Always set for automation |
| `check` | Raise on non-zero exit | Use when exceptions fit the flow |
| `cwd` | Working directory | Set deliberately |

## 💻 Code Example

```python
from __future__ import annotations

import subprocess
import sys
from dataclasses import dataclass


@dataclass(frozen=True)
class CommandResult:
    args: tuple[str, ...]
    returncode: int
    stdout: str
    stderr: str

    @property
    def ok(self) -> bool:
        return self.returncode == 0


def run_python_probe(message: str) -> CommandResult:
    if "\n" in message or "\r" in message:
        raise ValueError("message must stay on one line")

    completed = subprocess.run(
        [sys.executable, "-c", "import sys; print(sys.argv[1])", message],
        capture_output=True,
        text=True,
        timeout=5,
        check=False,
    )
    return CommandResult(
        args=tuple(str(part) for part in completed.args),
        returncode=completed.returncode,
        stdout=completed.stdout.strip(),
        stderr=completed.stderr.strip(),
    )


if __name__ == "__main__":
    result = run_python_probe("subprocess boundary ready")
    print(result.ok)
    print(result.stdout)
```

The example uses `sys.executable` so it starts the same Python interpreter that is already running the lesson. That avoids depending on whether `python`, `python3`, or `py` is available on the learner's machine.

## ⚠️ Common Mistakes

- Leaving `timeout` unset in scripts that may run on schedules.
- Assuming all output belongs in logs.
- Using `check=True` without catching `CalledProcessError` in user-facing tools.
- Ignoring `stderr` even when the command failed.
- Treating every non-zero exit code as the same kind of failure.

## 💡 Reminder

The `CompletedProcess` object is evidence. Read its return code and output deliberately instead of assuming the command worked.

## 🧼 Clean-Code Lens

- Wrap subprocess details in a small function.
- Return a domain result object instead of exposing raw subprocess objects everywhere.
- Keep output trimming and redaction near the boundary.
- Use `sys.executable` for examples that launch Python again.
- Decide whether `check=True` or `check=False` makes error handling clearer.

## 🧪 Practice Tasks

1. Change the probe to return stderr when the child command writes an error.
2. Add a `max_message_length` validation rule.
3. Write a wrapper that accepts only two approved probe modes.
4. Explain when `check=True` makes code simpler and when it hides useful failure details.

## ✅ Knowledge Check

1. What does `capture_output=True` capture?
2. Why should automation commands have a timeout?
3. What does a return code of `0` normally mean?
4. Why does the example use `sys.executable`?
5. What is the tradeoff between `check=True` and `check=False`?

## 🔑 Answer-Key Pointers

```text
TASKS
BEGIN
  CONSIDER: CompletedProcess, stdout, stderr, returncode
  WATCH: timeout, text mode, check behavior
  REVIEW: wrapper function, result object, output redaction
END
```

## 🔗 Resources

- [Official Python 3.14 `subprocess.run` documentation](https://docs.python.org/3.14/library/subprocess.html#subprocess.run)
- [Official Python 3.14 `sys.executable` documentation](https://docs.python.org/3.14/library/sys.html#sys.executable)
- [Official Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)

## 🧭 Takeaways

- `subprocess.run` is the beginner-friendly API for controlled one-shot commands.
- Structured arguments, explicit timeouts, and captured evidence make subprocess code reviewable.
- Return codes and stderr deserve careful handling, especially in automation.
