# Timeouts, Output Limits, And Exit Codes

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why subprocesses need runtime and output limits.
- Classify success, failure, timeout, and noisy-output results.
- Handle non-zero exit codes without losing useful evidence.
- Design tests for subprocess error paths.

## 🧠 Layman Explanation

Starting a child process is like sending someone into another room to do a task. You need a time limit, a way to hear whether they finished, and a rule for how much paperwork they can bring back.

> Key mental model: every subprocess needs a finish condition and an evidence limit.

## 🌍 Why This Matters

Automation can run unattended. If a child command hangs, waits for input, downloads too much data, or prints a huge error log, the parent script may freeze or fill storage. If the script ignores exit codes, it may report success after a failed command.

Professional wrappers classify outcomes:

- `ok` for exit code `0`;
- `failed` for non-zero exit codes;
- `timeout` when runtime exceeds the limit;
- `too_much_output` when output exceeds the review budget;
- `blocked` when validation refuses the command before execution.

## 📚 Concept Walkthrough

| Signal | Meaning | Review Action |
|---|---|---|
| `returncode == 0` | Command reported success | Keep concise evidence |
| non-zero return code | Command reported failure | Preserve stderr summary |
| `TimeoutExpired` | Command exceeded allowed time | Mark timeout and stop retry loops |
| Long stdout/stderr | Command may be noisy or leaking data | Truncate and record original length |
| Missing output | Some commands succeed silently | Do not treat silence as failure by itself |

## 💻 Code Example

```python
from __future__ import annotations

import subprocess
import sys
from dataclasses import dataclass


@dataclass(frozen=True)
class ReviewedRun:
    status: str
    returncode: int | None
    stdout_preview: str
    stderr_preview: str


def preview(text: str, limit: int = 120) -> str:
    if len(text) <= limit:
        return text
    return text[:limit] + "...<truncated>"


def run_with_review(script: str, timeout_seconds: float = 5) -> ReviewedRun:
    try:
        completed = subprocess.run(
            [sys.executable, "-c", script],
            capture_output=True,
            text=True,
            timeout=timeout_seconds,
            check=False,
        )
    except subprocess.TimeoutExpired as exc:
        stdout = exc.stdout if isinstance(exc.stdout, str) else ""
        stderr = exc.stderr if isinstance(exc.stderr, str) else ""
        return ReviewedRun("timeout", None, preview(stdout), preview(stderr))

    status = "ok" if completed.returncode == 0 else "failed"
    if len(completed.stdout) + len(completed.stderr) > 500:
        status = "too_much_output"
    return ReviewedRun(
        status=status,
        returncode=completed.returncode,
        stdout_preview=preview(completed.stdout.strip()),
        stderr_preview=preview(completed.stderr.strip()),
    )


if __name__ == "__main__":
    print(run_with_review("print('small success')"))
    print(run_with_review("import sys; print('bad', file=sys.stderr); raise SystemExit(2)"))
```

The wrapper keeps the original return code but translates raw subprocess behavior into terms that a report or calling function can understand.

## ⚠️ Common Mistakes

- Retrying timeout failures immediately without changing anything.
- Keeping megabytes of output in memory or logs.
- Raising on failure before saving stderr evidence.
- Assuming a non-zero return code always means the same business problem.
- Letting a command wait for interactive input in a scheduled script.

## 💡 Reminder

Limits are not pessimism. They are how automation remains predictable when a child program behaves badly.

## 🧼 Clean-Code Lens

- Convert raw subprocess results into a domain status.
- Truncate output before writing reports.
- Keep return codes available for debugging.
- Catch `TimeoutExpired` near the process boundary.
- Test timeout and failure paths with fake runners when practical.

## 🧪 Practice Tasks

1. Add `stdout_length` and `stderr_length` fields to the result.
2. Treat return code `2` as `usage_error` in a separate classifier.
3. Write a fake-runner test for `timeout` without sleeping.
4. Explain why output limits are both performance and privacy controls.

## ✅ Knowledge Check

1. Why should subprocess automation set a timeout?
2. What is the difference between stderr and a return code?
3. Why might a command with too much output be risky?
4. When should a wrapper preserve a non-zero return code?
5. Why are fake runners useful for timeout tests?

## 🔑 Answer-Key Pointers

```text
TASKS
BEGIN
  CONSIDER: returncode, stderr, timeout, output preview
  WATCH: noisy logs, hanging process, blind retries
  REVIEW: classify status, truncate evidence, test failure paths
END
```

## 🔗 Resources

- [Official Python 3.14 `subprocess.TimeoutExpired` documentation](https://docs.python.org/3.14/library/subprocess.html#subprocess.TimeoutExpired)
- [Official Python 3.14 `subprocess.CompletedProcess` documentation](https://docs.python.org/3.14/library/subprocess.html#subprocess.CompletedProcess)
- [Official Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)

## 🧭 Takeaways

- Subprocess wrappers need time, output, and status limits.
- Failure evidence is useful when it is concise and private.
- Fake runners let you test rare subprocess outcomes without slow or dangerous commands.
