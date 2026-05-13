# 05 - Quality Gates, Tests, Packaging, and Portfolio README

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Define acceptance criteria for a defensive automation capstone.
- Write tests that prove security and reliability guardrails.
- Describe a package-style project without overcomplicating distribution.
- Draft a portfolio README that communicates value and limits.
- Explain what evidence a reviewer should use to trust the project.

## 🧠 Layman Explanation

A finished portfolio project needs more than working code. It needs proof that the code was checked, instructions that a reviewer can follow, and a clear explanation of what the project does safely.

Testing is the receipt. Documentation is the label on the box.

> Mental model: a capstone is complete when another person can run it, test it, and understand its boundaries.

## 🌍 Why This Matters

Many beginner projects fail at handoff. They run only on the author's machine, depend on hidden files, or leave reviewers unsure whether the tool is safe. A professional capstone includes tests, fixture data, a README, and a short explanation of design choices.

## 📚 Concept Walkthrough

| Quality Gate | What It Proves | Example Test |
|---|---|---|
| Scope validation | Unsafe plans fail closed | Reject production wording |
| Path boundary | Files stay in approved roots | Reject `../outside` output |
| Redaction | Reports hide sensitive values | Token-like text becomes `[REDACTED]` |
| Determinism | Results can be reproduced | Use local fictional fixtures |
| README clarity | Humans understand the project | Explain scope and limits |

## 💻 Code Example

```python
from __future__ import annotations

import re
import unittest
from pathlib import Path


SECRET_RE = re.compile(r"(?i)(token|password|api[_-]?key)\s*[:=]\s*([^\s,;]+)")


def redact_text(text: str) -> str:
    return SECRET_RE.sub(lambda match: f"{match.group(1)}=[REDACTED]", text)


def ensure_inside(root: Path, candidate: Path) -> Path:
    resolved_root = root.resolve()
    resolved_candidate = candidate.resolve()
    if resolved_candidate != resolved_root and resolved_root not in resolved_candidate.parents:
        raise ValueError("path escaped root")
    return resolved_candidate


def readme_quality_check(text: str) -> list[str]:
    required_phrases = [
        "defensive",
        "local fixtures",
        "authorization",
        "limitations",
        "tests",
    ]
    lowered = text.lower()
    return [phrase for phrase in required_phrases if phrase not in lowered]


class CapstoneQualityTests(unittest.TestCase):
    def test_redaction_removes_secret_value(self) -> None:
        redacted = redact_text("api_key=abc123")
        self.assertNotIn("abc123", redacted)
        self.assertIn("[REDACTED]", redacted)

    def test_path_boundary_rejects_escape(self) -> None:
        root = Path.cwd() / ".verification-temp" / "month12-quality-demo" / "reports"
        with self.assertRaises(ValueError):
            ensure_inside(root, root.parent / "outside")

    def test_readme_mentions_required_portfolio_context(self) -> None:
        readme = """
        Defensive evidence review using local fixtures.
        Authorization is required before use.
        Limitations and tests are documented for reviewers.
        """
        self.assertEqual([], readme_quality_check(readme))


if __name__ == "__main__":
    unittest.main()
```

These tests do not prove every feature. They prove the project protects the promises that matter most.

## ⚠️ Common Mistakes

- Testing only the happy path.
- Publishing a README without limitations.
- Claiming the project is production-ready without evidence.
- Including generated reports that contain raw sensitive text.
- Treating packaging metadata as a replacement for project design.

## 💡 Reminder

The README should tell reviewers what to run, what to expect, what is safe, and what is intentionally out of scope.

## 🧼 Clean-Code Lens

- Keep tests focused on behavior.
- Use deterministic fixtures.
- Test guardrails directly.
- Keep package metadata minimal until the project needs distribution.
- Make portfolio claims match the evidence.

## 🧪 Practice Tasks

1. Add a test for unknown file suffixes.
2. Add a README section called "Safety Boundaries."
3. Write a `pyproject.toml` outline for a local CLI package.
4. Add a test that fails if a report contains a fake token value.
5. Write three acceptance criteria for the capstone.

## ✅ Knowledge Check

1. Why should tests cover unsafe inputs?
2. What should the README say about authorization?
3. Why are deterministic fixtures useful?
4. What does packaging structure help reviewers understand?
5. Why should portfolio claims avoid saying "production-ready" too early?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: guardrails, fail closed, regression protection
END

QUESTION 2
BEGIN
  CONSIDER: approved local use, no live targets, owner boundary
END

QUESTION 3
BEGIN
  CONSIDER: repeatable tests, stable reports, easier debugging
END

QUESTION 4
BEGIN
  CONSIDER: source, tests, fixtures, CLI entry point
END

QUESTION 5
BEGIN
  CONSIDER: honest scope, evidence, reviewer trust
END
```

## 🔗 Resources

- [Python 3.14 `unittest`](https://docs.python.org/3.14/library/unittest.html)
- [Python 3.14 `venv`](https://docs.python.org/3.14/library/venv.html)
- [Python Packaging User Guide: Packaging Python Projects](https://packaging.python.org/en/latest/tutorials/packaging-projects/)
- [OWASP Application Security Verification Standard](https://owasp.org/www-project-application-security-verification-standard/)

## 🧭 Takeaways

- Tests prove the capstone's safety promises.
- A README is part of the deliverable.
- Package-style structure improves reviewability.
- Claims should stay aligned with verified behavior.

