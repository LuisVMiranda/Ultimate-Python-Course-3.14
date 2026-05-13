# Organizing Tests And Running Discovery

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why production code and tests usually live in separate files.
- Name test files so `unittest` discovery can find them.
- Run one test file, one test class, or a discovered suite.
- Avoid import surprises when running tests from the wrong directory.
- Design a tiny project layout that stays beginner-friendly.

## 🧠 Layman Explanation

When a project has one file, running tests is simple. When it grows, you need a map. Test discovery is Python's way of walking through a project and finding files that look like tests.

The default convention is straightforward: files named like `test_something.py` contain methods named like `test_behavior`.

> Key mental model: discovery works best when your files are importable and predictably named.

## 🌍 Why This Matters

Teams run tests from editors, terminals, pre-commit hooks, CI systems, and release scripts. A predictable layout lets every tool run the same checks without a developer hand-picking files.

| Need | Habit |
|---|---|
| Run all checks quickly | Use `python -m unittest` or discovery |
| Run one focused area | Target a module, class, or method |
| Keep app code reusable | Put production functions outside test files |
| Avoid private data | Use tiny fictional fixtures in tests |

## 📚 Concept Walkthrough

`unittest` discovery imports test modules. That means filenames and directories matter.

| Piece | Example | Why It Matters |
|---|---|---|
| Production module | `ticket_rules.py` | Code can be imported by tests and app entry points. |
| Test module | `test_ticket_rules.py` | Matches default discovery pattern. |
| Test class | `TicketRuleTests` | Groups related behavior. |
| Test method | `test_rejects_blank_owner` | Discovered by method name. |

From a project directory, `python -m unittest` is a shortcut for basic discovery. Use `python -m unittest discover -s tests` when your tests live in a dedicated `tests/` directory.

## 💻 Code Example: A Tiny Discoverable Project

This single script creates a small project in a temporary directory and runs its tests through discovery. It is safe because it writes only to a temporary folder managed by Python.

```python
from __future__ import annotations

import subprocess
import sys
import tempfile
from pathlib import Path


PROJECT_CODE = """
def normalize_owner(owner: str) -> str:
    cleaned = owner.strip()
    if not cleaned:
        raise ValueError("owner is required")
    return cleaned.title()
"""


TEST_CODE = """
import unittest

from ticket_rules import normalize_owner


class TicketRuleTests(unittest.TestCase):
    def test_normalizes_owner_name(self):
        self.assertEqual(normalize_owner(" avery "), "Avery")

    def test_rejects_blank_owner(self):
        with self.assertRaises(ValueError):
            normalize_owner("   ")


if __name__ == "__main__":
    unittest.main()
"""


def build_demo_project(root: Path) -> None:
    (root / "ticket_rules.py").write_text(PROJECT_CODE, encoding="utf-8")
    (root / "test_ticket_rules.py").write_text(TEST_CODE, encoding="utf-8")


def run_discovery(root: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-m", "unittest", "discover"],
        cwd=root,
        text=True,
        capture_output=True,
        check=False,
    )


def main() -> None:
    with tempfile.TemporaryDirectory() as temporary:
        project_root = Path(temporary)
        build_demo_project(project_root)
        result = run_discovery(project_root)
        print(result.stdout)
        print(result.stderr)
        if result.returncode != 0:
            raise SystemExit(result.returncode)


if __name__ == "__main__":
    main()
```

This example uses `subprocess` only to run the current Python interpreter against a temporary local project. It does not call a shell, contact a network, or touch personal files.

## ⚠️ Common Mistakes

- Naming a file `ticket_tests.txt` and expecting Python discovery to run it.
- Running discovery from a directory where imports point at the wrong copy of the code.
- Depending on test method order.
- Printing sensitive fixture data when a test fails.
- Mixing app startup code with importable production functions.

## 💡 Reminder

The easiest test suite to run is the one with boring names and predictable imports.

## 🧼 Clean-Code Lens

- Use `test_*.py` filenames for beginner suites.
- Keep test modules importable.
- Run discovery from the project root.
- Avoid hidden dependencies on your local machine.
- Keep subprocess examples shell-free and bounded.

## 🧪 Practice Tasks

1. Change the test filename in the example and predict whether discovery still finds it.
2. Add a second test method for `"sam lee"`.
3. Run a single test class by module and class name.
4. Add a comment explaining why the example uses `sys.executable`.
5. Write a tiny project layout sketch for a two-file utility and its tests.

## ✅ Knowledge Check

1. What default filename pattern does `unittest` discovery look for?
2. Why must discovered test files be importable?
3. Why should tests not depend on execution order?
4. What does `python -m unittest` do when run without arguments?
5. Why is `shell=True` unnecessary and risky in this example?

## 🔑 Answer-Key Pointers

```text
TASKS
BEGIN
  TEST: naming pattern, extra case, targeted run
  EXPLAIN: current interpreter, project root, importable modules
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: test*.py, import, independence, discovery shortcut, shell boundary
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: unittest command-line interface](https://docs.python.org/3.14/library/unittest.html#command-line-interface)
- [Official Python 3.14 documentation: unittest test discovery](https://docs.python.org/3.14/library/unittest.html#test-discovery)
- [Official Python 3.14 documentation: subprocess](https://docs.python.org/3.14/library/subprocess.html)

## 🧭 Takeaways

- `unittest` discovery rewards predictable names.
- Production modules should be importable without running the app.
- Discovery imports tests, so project root and module layout matter.
- Shell-free subprocess usage can be safe when tightly bounded and explained.
