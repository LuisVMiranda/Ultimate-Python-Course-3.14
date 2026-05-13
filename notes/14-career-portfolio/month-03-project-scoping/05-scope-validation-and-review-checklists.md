# 05 - Scope Validation And Review Checklists

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Turn project-scope expectations into a checklist.
- Validate missing fields, unsafe markers, and oversized feature lists.
- Write a JSON review report for a scoped utility.
- Use deterministic checks without claiming final approval.
- Explain where automated scope review stops.

## 🧠 Layman Explanation

A scope checklist is like a pre-flight check for a project. It does not fly the plane, but it catches missing basics before takeoff.

Python can help review whether a project plan includes an audience, workflow, outputs, limits, milestones, and privacy notes. A passing checklist means "ready for human review," not "guaranteed to succeed."

> Mental model: automated scope checks catch omissions; humans judge usefulness.

## 🌍 Why This Matters

Portfolio reviewers often see projects that are half-built because the first version was never controlled. A scope checklist helps learners prove that they planned a finishable project.

| Checklist Area | Example Rule | Why It Helps |
|---|---|---|
| Completeness | Audience and workflow exist | Prevents vague plans |
| Safety | No secrets or real personal data | Protects public sharing |
| Size | No more than four features | Keeps first version finishable |
| Evidence | Acceptance checks exist | Supports project claims |
| Honesty | No inflated claims | Builds reviewer trust |

## 📚 Concept Walkthrough

A validation report should separate blockers from warnings.

| Result Type | Meaning | Example |
|---|---|---|
| Blocker | Must fix before review | Missing privacy note |
| Warning | Should inspect manually | Many milestones |
| Ready flag | Structural check passed | Ready for human review |
| Report file | Durable feedback | JSON summary |

## 💻 Code Example

This script validates a small scope dictionary and writes a local JSON report.

```python
from pathlib import Path
import json


REQUIRED_FIELDS = ("name", "audience", "workflow", "features", "limits", "acceptance_checks")
BLOCKED_TERMS = ("password", "secret", "token", ".env", "production ready", "guaranteed")


def validate_scope(scope: dict[str, object]) -> dict[str, object]:
    blockers: list[str] = []
    warnings: list[str] = []
    for field in REQUIRED_FIELDS:
        if not scope.get(field):
            blockers.append(f"Missing required field: {field}")

    features = scope.get("features", ())
    if isinstance(features, list) and len(features) > 4:
        blockers.append("Too many first-version features.")

    text = json.dumps(scope).lower()
    for term in BLOCKED_TERMS:
        if term in text:
            blockers.append(f"Blocked term found: {term}")

    if "fictional" not in text:
        warnings.append("State whether sample data is fictional.")

    return {
        "ready_for_human_review": not blockers,
        "blockers": blockers,
        "warnings": warnings,
    }


def write_report(path: Path, report: dict[str, object]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(report, indent=2), encoding="utf-8")


scope = {
    "name": "Practice Summary Helper",
    "audience": "beginner Python learners",
    "workflow": "summarize local fictional practice entries",
    "features": ["validate entries", "write Markdown summary"],
    "limits": ["fictional data only", "no accounts", "no cloud sync"],
    "acceptance_checks": ["missing date is rejected", "summary includes total minutes"],
}

report = validate_scope(scope)
write_report(Path("generated/month03-scope-validation/scope-review.json"), report)
print(report["ready_for_human_review"])
```

The JSON report is useful because it can be checked by a learner, mentor, or future script.

## ⚠️ Common Mistakes

- Treating a passing checklist as final approval.
- Blocking terms without reading the surrounding context.
- Forgetting that missing detail can be as risky as wrong detail.
- Letting warnings pile up without revising the plan.
- Checking project size after implementation is already large.

## 💡 Reminder

Use the checklist early enough that it can still change the project.

## 🧼 Clean-Code Lens

- Keep required fields and blocked terms as constants.
- Return structured report data.
- Keep JSON writing separate from validation.
- Use names like `ready_for_human_review` to avoid false approval language.
- Keep validation deterministic so tests can rely on it.

## 🧪 Practice Tasks

1. Add `privacy_notes` as a required field.
2. Add a warning when there are more than four acceptance checks.
3. Add a blocked term for "expert-level."
4. Write a second scope dictionary that fails validation.
5. Explain what a mentor should review after the checklist passes.

## ✅ Knowledge Check

1. What is the purpose of a scope checklist?
2. Why should blockers and warnings be separate?
3. Why should the report say `ready_for_human_review`?
4. Why are blocked terms not enough for privacy review?
5. Why is deterministic validation useful?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: omissions, size, safety, readiness for review
END

QUESTION 2
BEGIN
  CONSIDER: must fix, inspect manually, revision priority
END

QUESTION 3
BEGIN
  CONSIDER: not final approval, human judgment, honest boundary
END

QUESTION 4
BEGIN
  CONSIDER: context, screenshots, names, private paths
END

QUESTION 5
BEGIN
  CONSIDER: repeatable tests, predictable feedback, regression checks
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: json](https://docs.python.org/3.14/library/json.html)
- [Official Python 3.14 documentation: pathlib](https://docs.python.org/3.14/library/pathlib.html)
- [Official Python 3.14 documentation: dictionaries](https://docs.python.org/3.14/tutorial/datastructures.html#dictionaries)
- [GitHub Docs: About READMEs](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-readmes)

## 🧭 Takeaways

- Scope validation catches missing structure and obvious risk.
- JSON reports make review feedback durable.
- Passing automation means ready for human review, not ready to publish.
- Good portfolio habits include privacy and honesty checks before coding.

