# Linting For Common Risk Patterns

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain linting as pattern-based code feedback.
- Detect a few beginner-risk patterns with `ast`.
- Decide when a lint warning needs a code change or a documented exception.
- Keep lint output focused on actionable risks.

## 🧠 Layman Explanation

A linter is like a checklist reviewer. It does not understand every business goal, but it can quickly notice patterns that often lead to mistakes.

For example, a linter can warn about a bare `except`, a mutable default argument, or a function that silently ignores a problem.

> Key mental model: a linter catches patterns that are suspicious often enough to deserve attention.

## 🌍 Why This Matters

Production bugs often start with small patterns that looked harmless: a broad exception hides the real failure, a mutable default list shares state between calls, or a debug print leaks information into logs.

Professional projects use mature linters such as Ruff because they include hundreds of tested rules. This lesson builds a tiny linter only to make the idea concrete.

## 📚 Concept Walkthrough

| Pattern | Why It Is Risky | Better Habit |
|---|---|---|
| Bare `except` | Hides unexpected failures | Catch specific exceptions |
| Mutable default list | Shares state between calls | Use `None` and create a new list |
| Debug `print()` | Can leak noisy or private output | Use logging with clear levels |
| Unused variable | Signals unfinished code | Remove or rename intentionally |
| Blanket suppression | Hides future problems | Suppress one rule with a reason |

Warnings are not verdicts. They are prompts for engineering judgment.

## 💻 Code Example

Save this as `local_lint_rules.py` and run it with `python local_lint_rules.py`.

```python
from __future__ import annotations

import ast
from dataclasses import dataclass


@dataclass(frozen=True)
class LintIssue:
    rule: str
    line: int
    message: str


def lint_source(source: str) -> list[LintIssue]:
    tree = ast.parse(source)
    issues: list[LintIssue] = []

    for node in ast.walk(tree):
        if isinstance(node, ast.ExceptHandler) and node.type is None:
            issues.append(LintIssue("LOCAL001", node.lineno, "bare except hides failures"))

        if isinstance(node, ast.FunctionDef):
            for default in node.args.defaults:
                if isinstance(default, (ast.List, ast.Dict, ast.Set)):
                    issues.append(
                        LintIssue(
                            "LOCAL002",
                            node.lineno,
                            "mutable default argument can share state",
                        )
                    )

        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
            if node.func.id == "print":
                issues.append(LintIssue("LOCAL003", node.lineno, "debug print in library code"))

    return sorted(issues, key=lambda issue: (issue.line, issue.rule))


def format_lint_report(filename: str, issues: list[LintIssue]) -> list[str]:
    if not issues:
        return [f"PASS: {filename}"]
    return [
        f"FAIL: {filename}:{issue.line}: {issue.rule}: {issue.message}"
        for issue in issues
    ]


def main() -> None:
    sample = """
def collect_status(raw_status, seen=[]):
    try:
        seen.append(raw_status.strip().lower())
    except:
        print("bad status")
    return seen
"""
    for line in format_lint_report("status_tools.py", lint_source(sample)):
        print(line)


if __name__ == "__main__":
    main()
```

The example deliberately flags only a few patterns. A real linter needs far more rule design, configuration, tests, and false-positive handling.

## ⚠️ Common Mistakes

- Treating every lint warning as equally important.
- Disabling a rule globally because of one uncomfortable warning.
- Letting debug prints leak private values into CI logs.
- Writing clever code to silence a linter instead of improving clarity.
- Enabling advanced rules before the team knows how to act on them.

## 💡 Reminder

Lint warnings should help you ask better questions: "What can go wrong here, and is the code making that risk clear?"

## 🧼 Clean-Code Lens

- Prefer specific exception handling.
- Avoid mutable default arguments.
- Keep library code quiet unless it intentionally logs.
- Keep rule names stable so teams can discuss them.
- Document rare suppressions with a reason.

## 🧪 Practice Tasks

1. Replace the mutable default list with `None` and create a list inside the function.
2. Replace the bare `except` with `except AttributeError:`.
3. Remove the debug `print()` and return a clear error value instead.
4. Add a rule that flags function names shorter than three characters.
5. Write a one-sentence policy for when a `noqa` suppression is acceptable.

## ✅ Knowledge Check

1. What does a linter usually look for?
2. Why is a bare `except` risky?
3. Why can a mutable default argument surprise beginners?
4. Why might `print()` be inappropriate in library code?
5. What should a developer do before suppressing a lint warning?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  KEYWORDS: patterns, suspicious code, repeatable rules
END

CHECK 2
BEGIN
  KEYWORDS: hides failures, catches too much, debugging harder
END

CHECK 3
BEGIN
  KEYWORDS: shared object, repeated calls, hidden state
END

CHECK 4
BEGIN
  KEYWORDS: noisy output, private data, logging policy
END

CHECK 5
BEGIN
  KEYWORDS: understand warning, narrow suppression, reason
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: ast](https://docs.python.org/3.14/library/ast.html)
- [Official Python 3.14 documentation: function definitions](https://docs.python.org/3.14/reference/compound_stmts.html#function-definitions)
- [Ruff official documentation: rules](https://docs.astral.sh/ruff/rules/)

## 🧭 Takeaways

- Linters catch common risk patterns before review.
- A warning is feedback, not automatic proof of a bug.
- Mature tools are better than homegrown linters for real projects.
- Good lint policy balances consistency, safety, and human judgment.
