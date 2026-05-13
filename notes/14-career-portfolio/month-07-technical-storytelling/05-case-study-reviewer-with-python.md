# 05 - Case Study Reviewer With Python

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Build a local reviewer for project case-study drafts.
- Represent case-study sections as structured Python data.
- Produce blockers and warnings instead of vague feedback.
- Save a JSON review report for later revision.
- Keep the review local, deterministic, and privacy-aware.

## 🧠 Layman Explanation

Before you share a case study, you can ask a simple Python program to inspect the draft for missing parts, weak proof, private markers, and inflated claims.

The program is not a writing teacher. It is a checklist that does not get tired.

> Mental model: use Python as a pre-publication checklist, then use human judgment to improve the story.

## 🌍 Why This Matters

Many portfolio mistakes are predictable. Drafts often miss proof, hide limitations, overclaim impact, or accidentally include private details. A local reviewer helps learners catch these issues before asking a mentor or recruiter to read the story.

This lesson keeps review data fictional and local. It does not call external services, upload text, or inspect a real repository.

## 📚 Concept Walkthrough

| Reviewer Part | Responsibility | Safety Value |
|---|---|---|
| Data model | Holds case-study facts | Avoids loose text handling |
| Blocker rules | Stop unsafe or incomplete drafts | Prevents public mistakes |
| Warning rules | Suggest improvement | Supports revision |
| JSON report | Saves review output | Makes feedback traceable |
| Local output path | Keeps artifacts predictable | Avoids private directories |

## 💻 Code Example

This reviewer writes a JSON report under `generated/month07-case-study-review/`.

```python
from dataclasses import dataclass
from pathlib import Path
import json


BLOCKED_MARKERS = ("password", "api key", "secret", "real customer", "home address")
INFLATED_MARKERS = ("guaranteed", "perfect", "production ready", "job ready")


@dataclass(frozen=True)
class CaseStudyDraft:
    title: str
    audience: str
    problem: str
    decisions: tuple[str, ...]
    evidence: tuple[str, ...]
    limitations: tuple[str, ...]
    next_steps: tuple[str, ...]
    boundary: str


def all_text(draft: CaseStudyDraft) -> str:
    values = [
        draft.title,
        draft.audience,
        draft.problem,
        draft.boundary,
        *draft.decisions,
        *draft.evidence,
        *draft.limitations,
        *draft.next_steps,
    ]
    return " ".join(values).lower()


def review_case_study(draft: CaseStudyDraft) -> dict[str, list[str] | bool]:
    blockers: list[str] = []
    warnings: list[str] = []
    text = all_text(draft)

    if len(draft.audience.split()) < 5:
        blockers.append("audience is too vague")
    if len(draft.problem.split()) < 10:
        blockers.append("problem needs clearer context")
    if len(draft.decisions) < 2:
        warnings.append("include at least two decisions or tradeoffs")
    if len(draft.evidence) < 3:
        blockers.append("include at least three evidence items")
    if len(draft.limitations) < 2:
        blockers.append("include at least two limitations")
    if len(draft.next_steps) < 2:
        warnings.append("include at least two next steps")
    if "does not prove" not in draft.boundary.lower():
        blockers.append("boundary should say what the story does not prove")

    for marker in BLOCKED_MARKERS:
        if marker in text:
            blockers.append(f"private or unsafe marker found: {marker}")
    for marker in INFLATED_MARKERS:
        if marker in text:
            blockers.append(f"inflated claim marker found: {marker}")

    return {
        "ready_for_feedback": not blockers,
        "blockers": blockers,
        "warnings": warnings,
    }


def write_report(report: dict[str, list[str] | bool], output_dir: Path) -> Path:
    if output_dir.is_absolute() or output_dir.parts[:1] != ("generated",):
        raise ValueError("Output must stay inside generated/.")
    output_dir.mkdir(parents=True, exist_ok=True)
    report_path = output_dir / "case-study-review.json"
    report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    return report_path


draft = CaseStudyDraft(
    title="Learning Log Validator Case Study",
    audience="A mentor reviewing beginner Python portfolio evidence",
    problem="Learning entries were inconsistent, hard to review, and unsafe to publish without checks.",
    decisions=("Use local JSON for inspectable storage", "Separate blockers from warnings in the report"),
    evidence=("unittest clean case", "unittest unsafe marker case", "sample JSON report"),
    limitations=("Local files only", "No account login or synchronization"),
    next_steps=("Add CSV export", "Add README examples for mentor review"),
    boundary="This case study does not prove job readiness, security approval, or production readiness.",
)

report = review_case_study(draft)
path = write_report(report, Path("generated/month07-case-study-review"))
print(path)
print(report["ready_for_feedback"])
```

The report gives a learner something concrete to fix before publishing or asking for feedback.

## ⚠️ Common Mistakes

- Letting the checker upload draft text to an external service.
- Treating an automated review as final approval.
- Hiding blockers because they are inconvenient.
- Writing generated files outside a predictable folder.
- Forgetting to review private markers in all story fields.

## 💡 Reminder

A checker can catch structure and safety problems. It cannot replace human judgment about clarity and relevance.

## 🧼 Clean-Code Lens

- Keep review output structured as blockers and warnings.
- Use `pathlib.Path` for output paths.
- Write JSON with UTF-8 encoding.
- Guard output paths so practice artifacts stay under `generated/`.
- Make the review deterministic so it can be tested.

## 🧪 Practice Tasks

1. Add a warning when the title has fewer than four words.
2. Add a blocker when evidence contains only screenshots.
3. Add a `results` field and require at least two result statements.
4. Write the report to a different folder under `generated/`.
5. Explain why this checker is not a publication approval system.

## ✅ Knowledge Check

1. What is the difference between a blocker and a warning?
2. Why should generated reports stay under `generated/`?
3. Why is JSON useful for a review report?
4. What privacy markers should a case-study checker block?
5. Why does a passing checker not prove the story is good enough to publish?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: stop sharing, improve later, severity, action
END

QUESTION 2
BEGIN
  CONSIDER: predictable artifacts, cleanup, no private path
END

QUESTION 3
BEGIN
  CONSIDER: structured findings, repeatable review, machine-readable
END

QUESTION 4
BEGIN
  CONSIDER: password, API key, real customer, address, secret
END

QUESTION 5
BEGIN
  CONSIDER: automated limits, human clarity, evidence review, context
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: pathlib](https://docs.python.org/3.14/library/pathlib.html)
- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 documentation: json](https://docs.python.org/3.14/library/json.html)
- [GitHub Docs: Writing on GitHub](https://docs.github.com/en/get-started/writing-on-github)

## 🧭 Takeaways

- A local reviewer catches missing structure, unsafe text, and inflated claims.
- Blockers should stop sharing until fixed.
- Warnings should guide revision.
- Automated review is useful preparation, not final approval.

