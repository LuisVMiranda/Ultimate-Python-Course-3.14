# 03 - Refactoring with Tests and Quality Gates

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain refactoring as changing structure without changing behavior.
- Use tests as a safety net before reorganizing code.
- Create a small quality checklist for a Python package.
- Avoid confusing performance tweaks with refactoring.

## 🧠 Layman Explanation

Refactoring is like reorganizing a toolbox. You are not buying new tools or changing what the tools do. You are arranging them so the next job is easier. If you lose a screwdriver during the cleanup, the reorganization failed.

In code, the "lost screwdriver" is broken behavior. Tests help you notice that breakage quickly. Before you split a long function, rename a module, or replace a dictionary with a dataclass, tests should prove the visible behavior still works.

> Mental model: refactoring changes the shape of the code, not the promise of the program.

## 🌍 Why This Matters

Real projects often begin messy. A developer may first make the program work, then improve the structure. Professional refactoring requires discipline:

- Start with tests for the behavior users depend on.
- Change one thing at a time.
- Run checks after each meaningful change.
- Keep commit or change notes understandable.
- Avoid sneaking in unrelated features.

Even without a formal CI system, a beginner can build a local quality gate that catches common mistakes.

## 📚 Refactoring vs Other Changes

| Change Type | Meaning | Example |
|---|---|---|
| Refactor | Same behavior, cleaner structure | Move risk rules into `analyzer.py` |
| Bug fix | Behavior changes because old behavior was wrong | Treat `DONE` and `done` consistently |
| Feature | New behavior is added | Add JSON report output |
| Optimization | Same behavior, faster or lower memory | Stream rows instead of loading all rows |
| Documentation | Explanation changes | Improve README usage examples |

Mixing all five in one change makes review harder. Keep capstone work focused.

## 💻 Test Before Refactor

This test describes expected behavior without caring how `is_risky()` is implemented.

```python
from datetime import date
from unittest import TestCase


class RiskRuleTests(TestCase):
    def test_blocked_task_is_risky(self) -> None:
        task = Task(
            task_id="T-100",
            title="Update billing report",
            due_date=date(2026, 5, 20),
            priority="normal",
            status="blocked",
        )

        self.assertTrue(is_risky(task, today=date(2026, 5, 1)))
```

After this test passes, you can move `is_risky()` to another module or simplify its internal variables. If the test still passes, the visible behavior survived.

## 💻 Tiny Quality Gate Script

A quality gate is a repeatable set of checks. Beginners can start with `unittest` discovery and a lightweight syntax compile check.

```python
from pathlib import Path
import py_compile
import subprocess
import sys


def compile_sources(source_root: Path) -> None:
    for path in source_root.rglob("*.py"):
        py_compile.compile(str(path), doraise=True)


def run_tests() -> int:
    completed = subprocess.run(
        [sys.executable, "-m", "unittest", "discover"],
        check=False,
    )
    return completed.returncode
```

This is intentionally small. Later projects may use dedicated tools, but the habit is the same: checks should be explicit, repeatable, and easy to run.

## 🧪 Quality Gate Checklist

| Gate | Question It Answers |
|---|---|
| Syntax compile | Do Python files parse? |
| Unit tests | Does expected behavior still work? |
| Edge-case tests | Do invalid rows fail safely? |
| Sample command | Can a user run the documented command? |
| README review | Can a stranger install and use it? |
| Privacy scan | Do samples, errors, and reports avoid real sensitive data? |

## 🔐 Reliability and Security Notes

Quality gates are not only about correctness. They also prevent risky habits:

- Tests should include malformed CSV rows.
- Error messages should avoid dumping full private rows.
- Temporary files should be created in test-controlled directories.
- Commands in documentation should not require secrets.
- Release notes should not mention private customer or company details.

## ⚠️ Common Mistakes

- Calling a behavior change a refactor.
- Refactoring before any tests exist.
- Changing many modules and adding features in the same pass.
- Trusting manual testing only.
- Testing only the happy path.
- Making quality checks so complicated that nobody runs them.

## 💡 Reminder

The best quality gate is the one you can actually run every time you change the project.

## 🧼 Clean-Code Lens

- Write behavior tests before moving code.
- Keep tests readable enough to explain in an interview.
- Prefer one focused refactor at a time.
- Name tests after behavior, not implementation details.
- Keep quality commands documented in the README.
- Separate correctness checks from benchmark scripts.

## 🧪 Practice Tasks

1. Write three tests for `is_risky()` covering blocked, overdue, and completed tasks.
2. Write one test for an invalid task status.
3. Split one long function into parsing, analysis, and reporting functions.
4. Run a syntax compile check after the split.
5. Write a short refactor note explaining what changed and what stayed the same.

## ✅ Knowledge Check

1. What makes a change a refactor instead of a feature?
2. Why should tests avoid depending on internal helper variable names?
3. What should a local quality gate include for this capstone?
4. Why is malformed input part of quality testing?
5. Why should performance measurements stay separate from normal unit tests?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: blocked true, overdue true, done false when completed
END

TASK 2
BEGIN
  CONSIDER: unknown status, validation error, row context without private dump
END

TASK 3
BEGIN
  CONSIDER: parse row, analyze task, format report
END

TASK 4
BEGIN
  CONSIDER: py_compile, source root, unittest discover
END

TASK 5
BEGIN
  CONSIDER: same behavior, clearer modules, tests passed
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: same behavior, public behavior tests, syntax plus tests, unsafe input, noisy timing
END
```

## 🔗 Resources

- [Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
- [Python 3.14 `py_compile` documentation](https://docs.python.org/3.14/library/py_compile.html)
- [Python 3.14 `subprocess` documentation](https://docs.python.org/3.14/library/subprocess.html)
- [Python Packaging User Guide: Packaging Python Projects](https://packaging.python.org/en/latest/tutorials/packaging-projects/)

## 🧭 Takeaways

- Refactoring preserves behavior while improving structure.
- Tests make refactoring less dependent on hope.
- Quality gates should be small, repeatable, and documented.
- Invalid input and privacy risks belong in quality checks.
- Professional developers separate refactors, features, bug fixes, and optimizations.

