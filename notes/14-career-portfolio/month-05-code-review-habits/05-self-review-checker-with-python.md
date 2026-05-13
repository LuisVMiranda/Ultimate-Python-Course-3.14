# 05 - Self-Review Checker With Python

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Turn review checklist rules into Python checks.
- Inspect fictional changed-file metadata.
- Block private markers and risky generated paths.
- Write a local JSON self-review report.
- Explain the limits of automated review checks.

## 🧠 Layman Explanation

A self-review checker is like a smoke alarm. It cannot tell you whether the house is well designed, but it can warn you when something needs attention now.

Python can scan structured change notes for missing tests, missing documentation, risky paths, and private markers. That does not replace reading the code, but it prevents easy-to-miss mistakes.

> Mental model: automation catches repeated review rules; humans still judge design and usefulness.

## 🌍 Why This Matters

Before a learner asks for mentor feedback, they can run a local checker and fix obvious issues. This makes feedback time more valuable and shows professional preparation.

| Automated Check | Example Finding | Human Follow-Up |
|---|---|---|
| Missing tests | Code changed but no test evidence | Add or explain testing |
| Missing docs | User-facing behavior changed | Update README or usage note |
| Private marker | Text contains `.env` | Remove unsafe detail |
| Risky path | Output points outside `generated/` | Keep artifacts local and predictable |
| Vague summary | "stuff changed" | Explain behavior and reason |

## 📚 Concept Walkthrough

| Function | Responsibility | Why It Is Separate |
|---|---|---|
| `review_change()` | Check one changed file | Easy to test |
| `review_changes()` | Combine all findings | Central report logic |
| `write_report()` | Save JSON output | Isolates side effects |
| `contains_private_marker()` | Scan text consistently | Reusable safety rule |

The checker should use honest wording. A clean report can say `ready_for_human_review`; it should not say `approved`.

## 💻 Code Example

This script writes a local report for fictional changed files.

```python
from dataclasses import dataclass
from pathlib import Path
import json


BLOCKED_TERMS = ("password", "secret", "token", ".env", "home address")
SAFE_OUTPUT_PREFIX = "generated/"


@dataclass(frozen=True)
class ChangedFile:
    path: str
    summary: str
    tests: tuple[str, ...]
    docs_note: str
    output_path: str = ""


def contains_private_marker(text: str) -> str:
    lowered = text.lower()
    for term in BLOCKED_TERMS:
        if term in lowered:
            return term
    return ""


def review_change(change: ChangedFile) -> list[str]:
    findings: list[str] = []
    combined_text = " ".join((change.path, change.summary, change.docs_note, change.output_path))
    marker = contains_private_marker(combined_text)
    if marker:
        findings.append(f"blocked private marker: {marker}")
    if len(change.summary.split()) < 5:
        findings.append("summary is too vague")
    if change.path.endswith(".py") and not change.tests:
        findings.append("Python change needs test evidence or a clear reason")
    if change.path.lower().endswith(("readme.md", ".md")) and not change.docs_note.strip():
        findings.append("documentation change needs a docs note")
    if change.output_path and not change.output_path.startswith(SAFE_OUTPUT_PREFIX):
        findings.append("generated output should stay under generated/")
    return findings


def review_changes(changes: tuple[ChangedFile, ...]) -> dict[str, object]:
    findings = {change.path: review_change(change) for change in changes}
    blockers = {path: notes for path, notes in findings.items() if notes}
    return {"ready_for_human_review": not blockers, "findings": blockers}


def write_report(path: Path, report: dict[str, object]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(report, indent=2), encoding="utf-8")


changes = (
    ChangedFile(
        path="learning_log.py",
        summary="Rejects empty topics before writing a local report.",
        tests=("test_empty_topic_is_rejected",),
        docs_note="README mentions validation behavior.",
        output_path="generated/month05-review/report.json",
    ),
)

report = review_changes(changes)
write_report(Path("generated/month05-review/self-review.json"), report)
print(report["ready_for_human_review"])
```

The checker is intentionally small. It teaches repeatable review structure without pretending to understand every design choice.

## ⚠️ Common Mistakes

- Calling the generated report an approval.
- Scanning only summaries and ignoring paths.
- Writing reports outside predictable generated folders.
- Treating missing tests as harmless without a reason.
- Forgetting that humans still need to read the actual code.

## 💡 Reminder

Automation should reduce obvious misses; it should not replace careful reading.

## 🧼 Clean-Code Lens

- Keep path rules explicit.
- Keep private-marker checks reusable.
- Return findings instead of printing inside review functions.
- Write JSON with UTF-8.
- Use `ready_for_human_review` rather than `approved`.

## 🧪 Practice Tasks

1. Add a warning for changed files with more than one responsibility.
2. Add a test evidence exception for documentation-only changes.
3. Add a blocked term for `api_key`.
4. Change the output folder to another local `generated/` path.
5. Write two sentences explaining what the checker cannot judge.

## ✅ Knowledge Check

1. What does the self-review checker catch?
2. Why should generated reports stay under `generated/`?
3. Why does a Python file change need test evidence or a reason?
4. Why is `ready_for_human_review` better than `approved`?
5. What does the checker not replace?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: missing tests, missing docs, private markers, risky paths, vague summaries
END

QUESTION 2
BEGIN
  CONSIDER: predictable output, local cleanup, no random writes
END

QUESTION 3
BEGIN
  CONSIDER: behavior risk, regression, evidence
END

QUESTION 4
BEGIN
  CONSIDER: honest boundary, human review, no false approval
END

QUESTION 5
BEGIN
  CONSIDER: design judgment, usefulness, runtime behavior, real approval
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: json](https://docs.python.org/3.14/library/json.html)
- [Official Python 3.14 documentation: pathlib](https://docs.python.org/3.14/library/pathlib.html)
- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [GitHub Docs: Reviewing proposed changes in a pull request](https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/reviewing-changes-in-pull-requests/reviewing-proposed-changes-in-a-pull-request)

## 🧭 Takeaways

- Python can make self-review repeatable.
- Safety and evidence checks should block publication when they fail.
- Clean reports prepare human feedback; they do not approve the project.

