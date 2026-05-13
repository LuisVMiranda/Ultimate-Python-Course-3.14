# Processes, Shells, And Command Boundaries

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain what a child process is in everyday language.
- Describe the difference between running a program directly and asking a shell to interpret a command.
- Identify why subprocess automation is security-sensitive.
- Plan a command boundary before writing `subprocess` code.

## 🧠 Layman Explanation

Imagine Python as a team lead. Most of the time it does the work itself. Sometimes it asks another worker, such as Git, a linter, a backup tool, or another Python script, to do a specific job. That other worker is a separate process.

A shell is different. A shell is like a front desk that reads a whole line of text, expands shortcuts, connects pipes, interprets special characters, and then decides what programs to start. That power is useful for humans, but risky when text comes from users or files.

> Key mental model: start programs with structured arguments; use a shell only when you intentionally need shell language.

## 🌍 Why This Matters

Automation jobs often need to call tools outside Python: `git`, `ffmpeg`, `python -m unittest`, backup utilities, package managers, or internal scripts. If the wrapper is careless, a harmless-looking filename can become extra command syntax, a secret can appear in logs, or a scheduled job can freeze forever.

Professional subprocess code starts with a boundary review:

- What exact program may run?
- Which arguments are allowed?
- Which folder should it run in?
- How long may it run?
- Which environment variables may it see?
- How much output may it keep?

## 📚 Concept Walkthrough

| Idea | Plain Meaning | Practical Use |
|---|---|---|
| Process | A running program managed by the operating system | Run a formatter, test suite, or report converter |
| Child process | A process started by your Python program | Start another Python script and collect its result |
| Arguments | Structured values passed to a program | `["python", "-m", "unittest"]` |
| Shell | A command interpreter | Pipes, redirects, wildcards, and built-in commands |
| Boundary | A place where trust changes | User text becomes process input |

The safest beginner pattern is to design a command plan first, then later choose how to execute it.

## 💻 Code Example

```python
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class CommandPlan:
    program: str
    arguments: tuple[str, ...]
    cwd: Path
    timeout_seconds: float


def plan_python_check(workspace: Path, module_name: str) -> CommandPlan:
    clean_name = module_name.strip()
    if not clean_name.replace("_", "").replace(".", "").isalnum():
        raise ValueError("module name must contain only letters, numbers, dots, and underscores")
    if clean_name.startswith(".") or clean_name.endswith("."):
        raise ValueError("module name cannot start or end with a dot")
    if not workspace.exists():
        raise ValueError("workspace must already exist")
    return CommandPlan(
        program="python",
        arguments=("-m", clean_name),
        cwd=workspace,
        timeout_seconds=10.0,
    )


if __name__ == "__main__":
    plan = plan_python_check(Path.cwd(), "unittest")
    print(plan)
```

This example does not launch anything yet. It teaches the safer habit first: turn intent into a reviewable structure before starting a process.

## ⚠️ Common Mistakes

- Building one long command string because it "looks like the terminal."
- Letting user input choose the executable name.
- Forgetting that shell characters such as `;`, `&`, `|`, `$`, and `>` can have special meaning.
- Capturing output without thinking about secrets or private paths.
- Running from whatever current directory the process inherited by accident.

## 💡 Reminder

If you cannot explain what may run, where it may run, and what input it may receive, the subprocess boundary is not ready.

## 🧼 Clean-Code Lens

- Represent command intent with a small data structure.
- Keep validation separate from execution.
- Prefer allowlists over blocklists.
- Pass arguments as separate values, not one combined string.
- Make timeout, working directory, and environment choices explicit.

## 🧪 Practice Tasks

1. Write a `CommandPlan` for running a project health check.
2. Add validation that rejects empty argument values.
3. Create a table of allowed tools for a team automation script.
4. Explain when a shell might be justified and what extra review it needs.

## ✅ Knowledge Check

1. What is the difference between a child process and the Python process that starts it?
2. Why is a shell more dangerous than passing an argument list directly?
3. What should a command plan record before execution?
4. Why should user input not choose the executable directly?
5. What private information might appear in subprocess output?

## 🔑 Answer-Key Pointers

```text
TASKS
BEGIN
  CONSIDER: process, child process, argument list, shell language
  WATCH: user-controlled executable, inherited cwd, secret output
  REVIEW: allowlist, timeout, explicit cwd, structured plan
END
```

## 🔗 Resources

- [Official Python 3.14 `subprocess` documentation](https://docs.python.org/3.14/library/subprocess.html)
- [Official Python 3.14 `shlex` documentation](https://docs.python.org/3.14/library/shlex.html)
- [Official Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)

## 🧭 Takeaways

- Subprocesses are useful because Python can coordinate external tools.
- Shells are powerful because they interpret command language, which also makes them risky.
- A command plan makes execution reviewable, testable, and safer.
