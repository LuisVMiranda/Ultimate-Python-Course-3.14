# Continuous Integration As Team Safety Net

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain continuous integration in everyday language.
- Describe why CI belongs beside code review, not after it.
- Separate local checks from shared runner checks.
- Build a small Python summary for automated check results.

## 🧠 Layman Explanation

Continuous integration, often shortened to CI, is a shared inspection station for code changes. Before a change joins the main project, CI runs the same agreed checks in a clean environment and reports whether the change is safe enough to review or merge.

Think of it like a smoke alarm for software. It does not guarantee the whole building is perfect, but it warns the team quickly when something obvious is wrong.

> Key mental model: CI is not a magic quality machine; it is a repeatable team habit.

## 🌍 Why This Matters

On real teams, code can work on one laptop and fail on another because of missing dependencies, different operating systems, stale files, or forgotten commands. CI reduces that "works on my machine" gap by running checks in a predictable runner.

CI also creates a visible record. Reviewers can see whether tests passed, which command failed, and whether the failure is connected to the current change.

## 📚 Concept Walkthrough

| Idea | Plain Meaning | Professional Use |
|---|---|---|
| Change event | Something happened in the repository | Run checks on pull requests and pushes |
| Runner | Temporary machine that executes jobs | Reproduce checks away from a developer laptop |
| Job | Group of steps with one purpose | Test, lint, build, or publish |
| Step | One action inside a job | Check out code, install dependencies, run pytest |
| Status | Pass, fail, skipped, or cancelled result | Decide whether review can continue |

CI should start small. A useful first pipeline runs the same local commands learners already trust: compile checks, formatting or lint checks, and tests.

## 💻 Code Example

This local Python example summarizes fictional CI results. It does not call a network or a real CI provider.

```python
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class CheckResult:
    name: str
    passed: bool
    seconds: float
    public_message: str


def summarize_results(results: list[CheckResult]) -> list[str]:
    if not results:
        return ["NO CHECKS: configure at least one automated check"]

    summary: list[str] = []
    for result in results:
        status = "PASS" if result.passed else "FAIL"
        summary.append(f"{status}: {result.name} ({result.seconds:.1f}s) - {result.public_message}")
    return summary


def overall_status(results: list[CheckResult]) -> str:
    if not results:
        return "failed"
    if all(result.passed for result in results):
        return "passed"
    return "failed"


checks = [
    CheckResult("compile", True, 0.4, "Python files parsed"),
    CheckResult("tests", False, 2.1, "2 failing tests in ticket validation"),
]

for line in summarize_results(checks):
    print(line)
print(f"overall={overall_status(checks)}")
```

The example keeps messages public and stable. Real CI logs should avoid secrets, private customer data, and absolute local paths.

## ⚠️ Common Mistakes

- Treating CI as a replacement for writing meaningful tests.
- Adding many slow checks before the team trusts a small fast pipeline.
- Hiding the exact command that failed.
- Printing secrets, tokens, customer data, or machine-specific paths in logs.
- Ignoring local checks because CI exists.

## 💡 Reminder

CI is shared feedback. The best first pipeline is boring, fast, and easy to explain.

## 🧼 Clean-Code Lens

- Give each check a clear name.
- Keep failure messages actionable.
- Run cheap checks before expensive checks.
- Make commands deterministic.
- Keep logs safe for teammates and future reviewers.

## 🧪 Practice Tasks

1. Add a `CheckResult` for a lint check.
2. Change one check to pass and observe the overall status.
3. Add a function that returns only failed check names.
4. Write one public failure message that does not expose private data.
5. Explain which local command each fictional check represents.

## ✅ Knowledge Check

1. What problem does CI reduce for a team?
2. Why should CI failure messages be public and specific?
3. Why is a small trusted pipeline better than a large confusing one?
4. What is the difference between a runner and a job?
5. Why should local checks still matter after CI exists?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  KEYWORDS: shared runner, works on my machine, repeatable checks
END

CHECK 2
BEGIN
  KEYWORDS: review, logs, no secrets, actionable next step
END

CHECK 3
BEGIN
  KEYWORDS: trust, speed, debugging, maintainability
END

CHECK 4
BEGIN
  KEYWORDS: machine executes, grouped workflow purpose
END

CHECK 5
BEGIN
  KEYWORDS: fast feedback, developer habit, fewer remote surprises
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: unittest](https://docs.python.org/3.14/library/unittest.html)
- [GitHub Actions documentation: continuous integration](https://docs.github.com/en/actions/get-started/continuous-integration)
- [GitHub Actions documentation: building and testing Python](https://docs.github.com/en/actions/tutorials/build-and-test-code/python)
- [Official pytest documentation: how to invoke pytest](https://docs.pytest.org/en/stable/how-to/usage.html)

## 🧭 Takeaways

- CI turns team quality expectations into repeatable automated feedback.
- A runner checks code outside a developer's laptop.
- CI logs must be useful without exposing private information.
- Start with a small pipeline that the team can understand and maintain.
