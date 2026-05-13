# CI Evidence Security And Review Notes

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain how CI creates review evidence.
- Identify common CI security and privacy risks.
- Draft a safe review note for a tested package.
- Avoid overclaiming what a passing workflow proves.

## 🧠 Layman Explanation

CI is a public receipt for checks. It shows that the project ran certain steps in a runner, at a certain commit, with a certain result.

That receipt is useful, but it can also reveal too much if logs contain secrets, private paths, or untrusted text. A professional review note explains the useful evidence and names the remaining limits.

> Key mental model: CI logs are evidence, so treat them like public documents.

## 🌍 Why This Matters

Portfolio projects often use CI badges or screenshots. Those can help, but only if the underlying workflow is clear and safe. A passing badge without readable tests or commands is weak evidence. A workflow that prints secrets is a serious security mistake.

This lesson focuses on safe, local reasoning. It does not call GitHub, upload artifacts, or run remote workflows.

## 📚 Concept Walkthrough

| CI Area | Good Practice | Risk To Avoid |
|---|---|---|
| Workflow triggers | Run checks on pull requests and pushes | Running privileged actions on untrusted code blindly |
| Permissions | Start with least privilege | Giving broad token permissions by default |
| Secrets | Keep secrets out of tests and logs | Printing tokens or credentials |
| Artifacts | Upload only useful public-safe files | Uploading caches, local paths, or private records |
| Review notes | Explain commands and limits | Claiming CI proves everything |

## 💻 Code Example

```python
from __future__ import annotations

from dataclasses import dataclass


SENSITIVE_WORDS = ("token", "password", "secret", "api_key", "c:\\", "/home/")


@dataclass(frozen=True)
class CheckResult:
    name: str
    passed: bool
    command: str
    note: str


def is_public_safe(text: str) -> bool:
    lowered = text.lower()
    return not any(word in lowered for word in SENSITIVE_WORDS)


def build_review_note(results: list[CheckResult]) -> str:
    if not results:
        raise ValueError("at least one check result is required")

    lines = ["Quality Review Note", "==================="]
    for result in results:
        combined = f"{result.name} {result.command} {result.note}"
        if not is_public_safe(combined):
            raise ValueError(f"{result.name} includes sensitive review text")
        status = "PASS" if result.passed else "FAIL"
        lines.append(f"- {status}: {result.name} using `{result.command}`")
        lines.append(f"  Note: {result.note}")

    passed_count = sum(1 for result in results if result.passed)
    lines.append(f"Summary: {passed_count} of {len(results)} checks passed.")
    lines.append("Limit: passing checks support confidence but do not replace human review.")
    return "\n".join(lines)


if __name__ == "__main__":
    results = [
        CheckResult("compile", True, "python -m compileall src", "source files parse"),
        CheckResult("tests", True, "python -m pytest tests", "behavior checks passed"),
    ]
    print(build_review_note(results))
```

A simple workflow draft might include least-privilege permissions:

```yaml
name: quality

on:
  push:
  pull_request:

permissions:
  contents: read

jobs:
  tests:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v6
      - uses: actions/setup-python@v6
        with:
          python-version: "3.14"
          cache: "pip"
      - run: python -m pip install -e ".[test]"
      - run: python -m pytest tests
```

## ⚠️ Common Mistakes

- Printing secrets to prove that they exist.
- Uploading logs or artifacts without checking for private data.
- Using untrusted pull request titles or branch names directly in shell scripts.
- Giving broad workflow token permissions when read-only is enough.
- Saying CI proves the app is production-ready.

## 💡 Reminder

A review note should say what passed, how it was checked, and what still needs judgment.

## 🧼 Clean-Code Lens

- Keep sensitive-word checks centralized.
- Validate review text before formatting it.
- Use simple `PASS` and `FAIL` labels.
- Keep the final limitation visible.

## 🧪 Practice Tasks

1. Add a failed check result and inspect the summary.
2. Add `"private"` to `SENSITIVE_WORDS`.
3. Add an `artifact_name` field and validate it with `is_public_safe()`.
4. Write a review note for a local-only run.
5. Explain why `permissions: contents: read` is a safer default than broad write permissions.

## ✅ Knowledge Check

1. Why should CI logs be treated like public documents?
2. What does least-privilege workflow permission mean?
3. Why are untrusted workflow contexts dangerous in shell scripts?
4. What should a review note include besides pass or fail?
5. Why is a passing workflow not the same as production readiness?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  KEYWORDS: logs, artifacts, public review, privacy
END

CHECK 2
BEGIN
  KEYWORDS: only needed access, read by default, reduce blast radius
END

CHECK 3
BEGIN
  KEYWORDS: script injection, branch names, pull request text
END

CHECK 4
BEGIN
  KEYWORDS: command, evidence, limitation, next review
END

CHECK 5
BEGIN
  KEYWORDS: limited checks, environment difference, human judgment
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: unittest](https://docs.python.org/3.14/library/unittest.html)
- [Official Python 3.14 documentation: string methods](https://docs.python.org/3.14/library/stdtypes.html#string-methods)
- [GitHub Docs: building and testing Python](https://docs.github.com/en/actions/how-tos/writing-workflows/building-and-testing/building-and-testing-python)
- [GitHub Docs: script injections](https://docs.github.com/en/actions/concepts/security/script-injections)
- [GitHub Docs: automatic token authentication](https://docs.github.com/en/actions/security-guides/automatic-token-authentication)

## 🧭 Takeaways

- CI produces useful review evidence, but only for the checks it actually ran.
- Logs and artifacts need privacy review.
- Least-privilege workflow permissions reduce damage from mistakes.
- Honest review notes describe both confidence and limits.

