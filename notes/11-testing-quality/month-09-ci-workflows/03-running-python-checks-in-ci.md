# Running Python Checks In CI

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Order Python CI checks from cheap feedback to deeper verification.
- Explain why CI commands should be explicit.
- Build command lists without shell-string surprises.
- Design a simple check plan for a Python project.

## 🧠 Layman Explanation

A CI job is like a cooking station with a timer. If you put the steps in the wrong order, the result fails for the wrong reason. You cannot test an app before installing its dependencies, and you should not wait for a long test suite if Python cannot even parse the files.

Good CI ordering makes failures easier to understand.

> Key mental model: run the fastest trustworthy checks before the slower ones.

## 🌍 Why This Matters

In professional projects, CI time is shared team time. Slow or confusing pipelines delay review, hide simple mistakes, and frustrate contributors. A clear Python check order usually starts with setup, then syntax or formatting, then lint-style checks, then unit tests, then heavier integration tests.

This does not mean every project needs every tool. It means every command should earn its place.

## 📚 Concept Walkthrough

| Check Type | Typical Command | Why It Runs There |
|---|---|---|
| Environment display | `python -c "import sys; print(sys.version)"` | Confirms the runner uses the expected Python |
| Install | `python -m pip install -r requirements.txt` | Prepares dependencies before imports |
| Syntax check | `python -m compileall src tests` | Finds parse errors early |
| Lint or format check | `ruff check .` or similar | Catches style and risk patterns |
| Tests | `python -m pytest` | Verifies behavior |

A beginner workflow can use only standard-library commands and pytest until the project adopts a maintained lint tool.

## 💻 Code Example

This example builds command arguments as lists. That habit avoids shell quoting problems and mirrors the safer subprocess style from earlier automation lessons.

```python
from __future__ import annotations

from dataclasses import dataclass


PYTHON_COMMAND = "python"


@dataclass(frozen=True)
class CommandStep:
    name: str
    args: list[str]


def build_python_check_plan(use_pytest: bool = True) -> list[CommandStep]:
    steps = [
        CommandStep("show-python-version", [PYTHON_COMMAND, "-c", "import sys; print(sys.version)"]),
        CommandStep("compile-source", [PYTHON_COMMAND, "-m", "compileall", "src", "tests"]),
    ]
    if use_pytest:
        steps.append(CommandStep("run-tests", [PYTHON_COMMAND, "-m", "pytest"]))
    else:
        steps.append(CommandStep("run-unittest", [PYTHON_COMMAND, "-m", "unittest", "discover"]))
    return steps


def command_preview(steps: list[CommandStep]) -> list[str]:
    return [f"{step.name}: {step.args}" for step in steps]


for line in command_preview(build_python_check_plan()):
    print(line)
```

The code previews commands instead of running them. In a real CI job, the workflow would run equivalent commands step by step.

## ⚠️ Common Mistakes

- Installing dependencies after tests start.
- Running one huge shell script so the failing command is hard to identify.
- Using `pytest` without knowing whether it is installed.
- Letting tests depend on local files that are not committed.
- Printing environment variables that may contain secrets.

## 💡 Reminder

A CI command should be something a teammate can run locally when debugging a failure.

## 🧼 Clean-Code Lens

- Keep commands explicit and named.
- Prefer `python -m tool_name` when it improves interpreter consistency.
- Make dependency installation a separate visible step.
- Avoid shell-specific syntax when the workflow should be cross-platform.
- Treat output as shared project evidence.

## 🧪 Practice Tasks

1. Add a `CommandStep` for a formatter check.
2. Change the plan to use `unittest` instead of pytest.
3. Write a failure message for a missing dependency.
4. Explain why compile checks can run before behavior tests.
5. List one check that would be too slow for every small pull request.

## ✅ Knowledge Check

1. Why should CI display the Python version?
2. Why is command order important?
3. Why can list-style command arguments be safer than one shell string?
4. When might a project use `unittest discover` instead of pytest?
5. Why should CI commands be reproducible locally?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  KEYWORDS: runner version, debugging, Python 3.14 baseline
END

CHECK 2
BEGIN
  KEYWORDS: setup before tests, cheap failures first, clearer logs
END

CHECK 3
BEGIN
  KEYWORDS: quoting, shell injection, explicit arguments
END

CHECK 4
BEGIN
  KEYWORDS: standard library, no third-party dependency, simple suite
END

CHECK 5
BEGIN
  KEYWORDS: developer reproduction, trust, faster fixes
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: subprocess security considerations](https://docs.python.org/3.14/library/subprocess.html#security-considerations)
- [Official Python 3.14 documentation: compileall](https://docs.python.org/3.14/library/compileall.html)
- [Official Python 3.14 documentation: unittest command-line interface](https://docs.python.org/3.14/library/unittest.html#command-line-interface)
- [Official pytest documentation: how to invoke pytest](https://docs.pytest.org/en/stable/how-to/usage.html)
- [GitHub Actions documentation: building and testing Python](https://docs.github.com/en/actions/tutorials/build-and-test-code/python)

## 🧭 Takeaways

- CI checks should run in a clear, explainable order.
- Setup, syntax checks, quality checks, and tests answer different questions.
- Explicit commands are easier to debug and safer to review.
- Shared automation should be reproducible from a developer machine.
