# Static Analysis As Early Feedback

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain static analysis in everyday language.
- Distinguish static checks from unit tests.
- Use Python's parser to inspect code without running it.
- Treat tool output as feedback, not as a replacement for judgment.

## 🧠 Layman Explanation

Static analysis is like checking a recipe before cooking it. You can notice that a step is missing, a measurement looks strange, or an ingredient name is inconsistent before anyone turns on the stove.

In programming, static analysis checks source code as text or syntax. It does not need to run the whole program, call services, or click through an app.

> Key mental model: static analysis reads code before runtime, so it can catch some problems earlier than tests.

## 🌍 Why This Matters

Professional teams use static checks because humans miss repetitive details during review. A reviewer should spend energy on design, behavior, security, and maintainability, not on unused imports, syntax mistakes, and inconsistent formatting.

Static analysis is also useful when code should not be executed yet. For example, you can parse a new contribution before trusting it, inspect generated code, or check a command-line tool without touching real customer files.

## 📚 Concept Walkthrough

| Check Type | What It Sees | What It Cannot Prove |
|---|---|---|
| Syntax check | Whether Python can parse the file | Whether the behavior is correct |
| Formatting check | Whether code follows one style | Whether names and design are good |
| Lint check | Common risky or messy patterns | Whether every warning is important |
| Type/static check | Possible interface mismatches | Whether runtime data is always valid |
| Unit test | Behavior for selected examples | Whether untested paths are safe |

Static checks and tests work best together. Static tools catch broad, repeatable problems. Tests protect behavior.

## 💻 Code Example

Save this as `static_feedback.py` and run it with `python static_feedback.py`.

```python
from __future__ import annotations

import ast
from dataclasses import dataclass


@dataclass(frozen=True)
class StaticIssue:
    line: int
    message: str


def find_bare_except_blocks(source: str) -> list[StaticIssue]:
    tree = ast.parse(source)
    issues: list[StaticIssue] = []

    for node in ast.walk(tree):
        if isinstance(node, ast.ExceptHandler) and node.type is None:
            issues.append(
                StaticIssue(
                    line=node.lineno,
                    message="Use a specific exception instead of bare except.",
                )
            )

    return issues


def build_report(source: str) -> list[str]:
    issues = find_bare_except_blocks(source)
    if not issues:
        return ["PASS: no bare except blocks found"]
    return [f"line {issue.line}: {issue.message}" for issue in issues]


def main() -> None:
    sample_code = """
def parse_status(raw):
    try:
        return raw.strip().lower()
    except:
        return "unknown"
"""
    for line in build_report(sample_code):
        print(line)


if __name__ == "__main__":
    main()
```

This example parses code into an abstract syntax tree, often called an AST. The AST lets a tool inspect structure, such as exception handlers, without running the sample function.

## ⚠️ Common Mistakes

- Treating static analysis as magic proof that the program works.
- Running unknown code when parsing would be enough.
- Ignoring every warning until the report becomes useless.
- Enabling too many rules before learners understand the output.
- Arguing with tools instead of deciding which rules match the project.

## 💡 Reminder

Static analysis is early feedback. It is strongest when it is fast, repeatable, and paired with real tests.

## 🧼 Clean-Code Lens

- Keep check functions small and named after the risk they detect.
- Return structured issue data before formatting human-readable text.
- Avoid importing or executing project modules just to inspect source.
- Make warnings specific enough for a learner to act on.
- Prefer a few meaningful checks over a noisy wall of output.

## 🧪 Practice Tasks

1. Change the sample code to use `except ValueError:` and rerun the script.
2. Add another sample function with two bare `except` blocks.
3. Change `StaticIssue` to include a rule code such as `LOCAL001`.
4. Write one sentence explaining why parsing is safer than importing unknown code.
5. List two problems that this static check cannot catch.

## ✅ Knowledge Check

1. What does static analysis inspect before runtime?
2. Why should a static check avoid importing unknown project code?
3. What does the AST help the example inspect?
4. Why is a passing static check not the same as a passing test suite?
5. What makes a warning actionable?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  KEYWORDS: source text, syntax tree, before running
END

CHECK 2
BEGIN
  KEYWORDS: side effects, untrusted code, safer parsing
END

CHECK 3
BEGIN
  KEYWORDS: ExceptHandler, structure, line number
END

CHECK 4
BEGIN
  KEYWORDS: behavior, runtime data, selected examples
END

CHECK 5
BEGIN
  KEYWORDS: clear line, specific message, fix direction
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: ast](https://docs.python.org/3.14/library/ast.html)
- [Official Python 3.14 documentation: exceptions](https://docs.python.org/3.14/library/exceptions.html)
- [Ruff official documentation: the Ruff linter](https://docs.astral.sh/ruff/linter/)

## 🧭 Takeaways

- Static analysis checks code before it runs.
- Python's `ast` module can inspect structure without importing the code.
- Static checks are useful, but they do not replace behavior tests.
- A good warning tells the learner what risk exists and where to look.
