# Test Commands, Exit Codes And Fast Feedback

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Run Python tests through a stable command.
- Explain why exit codes matter to automation.
- Produce a small machine-readable test summary.
- Keep feedback fast without hiding important failures.

## 🧠 Layman Explanation

A CI runner does not understand whether your code "looks okay." It understands commands and exit codes. Exit code `0` means the command succeeded. A nonzero exit code means the gate failed.

> Key mental model: CI listens to the command's final signal, so your test command must fail loudly when the project is unsafe.

Fast feedback matters because developers need a useful answer while the change is still fresh in their mind. But fast does not mean shallow. The goal is to run the smallest set of checks that protects the change.

## 🌍 Why This Matters

Platform and DevOps teams often maintain the test command that every developer and CI runner uses. If local and CI commands drift, a change can pass on a laptop and fail after push. If the command hides failures, the team may merge broken code.

| Concern | Professional Habit | Why It Helps |
|---|---|---|
| Exit codes | Return nonzero on failed gates | CI can block unsafe changes |
| Determinism | Avoid time, network, and random drift | Failures are easier to reproduce |
| Speed | Separate quick checks from scheduled deep checks | Developers get timely feedback |
| Summary | Save concise evidence | Triage starts from facts |

## 📚 Concept Walkthrough

For beginner projects, `python -m unittest discover` is a good standard-library test gate. It discovers test files and reports failures. A wrapper script can add timing, JSON summary output, and a clean failure message.

Keep wrapper scripts boring. They should not rewrite tests, contact production, delete files, or retry failures until they pass. Retrying a failing test inside the gate can hide real bugs.

## 💻 Code Example

This example runs a fake test command so it is safe in any lesson environment. The same pattern works with a real command such as `python -m unittest discover`.

```python
from dataclasses import dataclass, asdict
import json
import subprocess
import time


@dataclass(frozen=True)
class TestSummary:
    command: list[str]
    exit_code: int
    duration_seconds: float
    status: str


def run_test_gate(command: list[str], timeout_seconds: int = 20) -> TestSummary:
    started = time.perf_counter()
    try:
        completed = subprocess.run(
            command,
            text=True,
            capture_output=True,
            timeout=timeout_seconds,
            check=False,
        )
        exit_code = completed.returncode
    except subprocess.TimeoutExpired:
        exit_code = 124

    duration = round(time.perf_counter() - started, 3)
    status = "passed" if exit_code == 0 else "failed"
    return TestSummary(command, exit_code, duration, status)


def to_json(summary: TestSummary) -> str:
    return json.dumps(asdict(summary), indent=2, sort_keys=True)


if __name__ == "__main__":
    summary = run_test_gate(["python", "-c", "print('tests passed')"])
    print(to_json(summary))
    raise SystemExit(summary.exit_code)
```

## ⚠️ Common Mistakes

- Swallowing a nonzero exit code and still returning success.
- Running live network tests in the default pull-request gate.
- Mixing slow release checks into every small branch update.
- Printing full environment variables or secrets in debug output.

## 💡 Reminder

The best test command is boring, repeatable, and honest about failure.

## 🧼 Clean-Code Lens

- Use a single source of truth for the local and CI test command.
- Capture enough output for debugging, but do not store unlimited logs.
- Keep timeout behavior explicit.
- Return the command's real exit code unless you intentionally classify the failure.

## 🧪 Practice Tasks

1. Replace the fake command with `python -m unittest discover` in a local project.
2. Add a maximum duration policy and print `SLOW` when the gate takes too long.
3. Add a field called `gate_name` to the JSON summary.
4. Explain why the wrapper should not automatically rerun failed tests until they pass.

## ✅ Knowledge Check

1. What does exit code `0` normally mean?
2. Why should local and CI test commands match?
3. What problem does a timeout solve?
4. Why can live network tests make pull-request gates unreliable?
5. What should a concise test summary include?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: zero success, nonzero failure
  CONSIDER: same command locally and in CI
  WATCH: timeout prevents stuck runners
  WATCH: live network creates flakiness and privacy risk
END
```

## 🔗 Resources

- [Official Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
- [Official Python 3.14 `subprocess` documentation](https://docs.python.org/3.14/library/subprocess.html)
- [GitHub Actions: Workflow commands and logs](https://docs.github.com/en/actions/using-workflows/workflow-commands-for-github-actions)

## 🧭 Takeaways

- CI gates depend on reliable commands and exit codes.
- Fast feedback is an engineering design choice.
- A test wrapper should clarify failures, not hide them.
