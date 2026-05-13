# Formatting For Readable Diffs

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why formatting is a teamwork tool.
- Detect simple formatting drift without changing files.
- Separate formatting checks from behavior checks.
- Describe how formatters reduce code-review noise.

## 🧠 Layman Explanation

Formatting is like agreeing that every shared document uses the same margins and headings. The agreement does not make the ideas correct, but it makes the document easier to review.

In code, consistent formatting lets reviewers focus on meaning. If every file uses a different style, the review becomes a debate about spacing instead of behavior.

> Key mental model: formatters protect reviewer attention.

## 🌍 Why This Matters

Professional Python projects often use formatters such as Ruff Formatter or Black. A formatter makes low-value choices automatically: indentation, wrapping, blank lines, quote style, and similar details.

This lesson starts with a tiny local formatting checker so the idea is visible. Real teams should use a maintained formatter rather than writing a full formatter from scratch.

## 📚 Concept Walkthrough

| Formatting Concern | Why It Matters | Tool Habit |
|---|---|---|
| Final newline | Keeps text tools consistent | Check or fix automatically |
| Trailing whitespace | Creates meaningless diffs | Remove before review |
| Long lines | Harder to scan | Wrap or refactor |
| Inconsistent spacing | Distracts reviewers | Let formatter decide |
| Manual style debates | Slows teams | Adopt one shared config |

Formatting does not decide whether code is correct. It makes correctness easier to discuss.

## 💻 Code Example

Save this as `formatting_drift.py` and run it with `python formatting_drift.py`.

```python
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class FormattingIssue:
    line: int
    message: str


def find_formatting_drift(source: str, max_line_length: int = 88) -> list[FormattingIssue]:
    issues: list[FormattingIssue] = []
    lines = source.splitlines(keepends=True)

    if source and not source.endswith("\n"):
        issues.append(FormattingIssue(line=len(lines), message="file should end with newline"))

    for index, line in enumerate(lines, start=1):
        without_newline = line.rstrip("\n")
        if without_newline.rstrip(" \t") != without_newline:
            issues.append(FormattingIssue(line=index, message="trailing whitespace"))
        if len(without_newline) > max_line_length:
            issues.append(FormattingIssue(line=index, message="line is too long"))

    return issues


def check_source(name: str, source: str) -> list[str]:
    issues = find_formatting_drift(source)
    if not issues:
        return [f"PASS: {name}"]
    return [f"FAIL: {name}:{issue.line}: {issue.message}" for issue in issues]


def main() -> None:
    sample = "def send_report(customer_name):    \n    return 'Hello, ' + customer_name"
    for line in check_source("support_report.py", sample):
        print(line)


if __name__ == "__main__":
    main()
```

This checker is intentionally small. It demonstrates the workflow: inspect source, produce specific findings, and avoid modifying files during a check.

## ⚠️ Common Mistakes

- Treating formatting as personal taste during every code review.
- Mixing automatic formatting changes with unrelated behavior changes.
- Editing files during a "check" command that should be read-only.
- Believing formatted code is automatically well-designed.
- Writing custom formatting tools when a maintained project tool already exists.

## 💡 Reminder

Formatting is not about winning style arguments. It is about making code review calmer and more useful.

## 🧼 Clean-Code Lens

- Keep check mode read-only.
- Make formatter changes in a separate commit when possible.
- Use one shared project configuration.
- Keep line-length rules practical, not dogmatic.
- Let humans review design and behavior after tools handle style.

## 🧪 Practice Tasks

1. Add a sample line longer than 88 characters.
2. Change `max_line_length` to 100 and compare the report.
3. Add a clean sample and confirm it passes.
4. Write a short team rule for separating formatting-only changes.
5. Explain why a formatter can reduce merge conflict noise.

## ✅ Knowledge Check

1. What problem does consistent formatting solve for reviewers?
2. Why should a check command avoid editing files?
3. What three issues does the example detect?
4. Why is formatting not the same as design quality?
5. When should a team prefer a maintained formatter?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  KEYWORDS: less noise, readable diffs, shared style
END

CHECK 2
BEGIN
  KEYWORDS: read-only verification, predictable gate
END

CHECK 3
BEGIN
  KEYWORDS: final newline, trailing whitespace, line length
END

CHECK 4
BEGIN
  KEYWORDS: behavior, naming, architecture, tests
END

CHECK 5
BEGIN
  KEYWORDS: real project, shared config, mature tooling
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: lexical analysis and indentation](https://docs.python.org/3.14/reference/lexical_analysis.html)
- [Ruff official documentation: the Ruff Formatter](https://docs.astral.sh/ruff/formatter/)
- [Black official documentation: the uncompromising code formatter](https://black.readthedocs.io/)

## 🧭 Takeaways

- Formatting keeps reviews focused on meaning.
- A formatting check should be deterministic and easy to understand.
- Real teams should standardize a maintained formatter.
- Formatted code still needs tests, review, and design judgment.
