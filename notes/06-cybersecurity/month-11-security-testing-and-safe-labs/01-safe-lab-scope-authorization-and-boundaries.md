# 01 - Safe Lab Scope, Authorization, and Boundaries

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why security testing needs written scope before code.
- Separate authorized local labs from live systems and real accounts.
- Validate a lab plan before running tests.
- Record safe boundaries in a way another reviewer can understand.

## 🧠 Layman Explanation

A safe security lab is like a driving practice area. You can learn steering, braking, and hazard awareness there because the space is controlled, approved, and designed for practice. You do not practice by driving into traffic and hoping everyone understands your intention.

In Python terms, a safe lab uses fictional files, local functions, and written approval. It does not point beginner scripts at real websites, coworkers' accounts, production logs, routers, or cloud assets.

> Mental model: security testing starts with permission and boundaries, not with a tool.

## 🌍 Why This Matters

Professional teams need security tests, but they also need trust. A developer who can prove authorization, explain scope, and keep tests harmless is much more useful than someone who runs noisy tools without context. Safe lab habits protect users, systems, employers, and the learner.

This month treats security testing as defensive quality engineering: tests should prove controls work and catch regressions.

## 📚 Concept Walkthrough

| Idea | Plain Meaning | Defensive Use |
|---|---|---|
| Authorization | Written permission to test | Prevents unauthorized activity |
| Scope | The exact target and allowed actions | Keeps the lab bounded |
| Fixture | Fake local test data | Avoids real user data |
| Category | The type of behavior under test | Connects tests to risks |
| Exclusion | Something the lab must not touch | Prevents accidental harm |

## 💻 Code Example

```python
from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path


ALLOWED_TARGET_TYPES = {"local-function", "local-fixture", "training-app"}
ALLOWED_CATEGORIES = {"input-validation", "redaction", "access-control", "error-handling"}
BLOCKED_WORDS = {"production", "internet", "real-user", "credential-guessing", "denial-of-service"}


@dataclass(frozen=True)
class LabPlan:
    lab_id: str
    owner: str
    approver: str
    target_type: str
    categories: tuple[str, ...]
    notes: str


def load_lab_plan(path: Path) -> LabPlan:
    data = json.loads(path.read_text(encoding="utf-8"))
    return LabPlan(
        lab_id=str(data["lab_id"]),
        owner=str(data["owner"]),
        approver=str(data["approver"]),
        target_type=str(data["target_type"]),
        categories=tuple(str(item) for item in data["categories"]),
        notes=str(data.get("notes", "")),
    )


def validate_lab_plan(plan: LabPlan) -> list[str]:
    issues: list[str] = []
    if not plan.lab_id.startswith("LAB-"):
        issues.append("lab id must start with LAB-")
    if not plan.owner.strip():
        issues.append("owner is required")
    if not plan.approver.strip():
        issues.append("approver is required")
    if plan.target_type not in ALLOWED_TARGET_TYPES:
        issues.append("target type must be local or training-only")
    unknown_categories = sorted(set(plan.categories) - ALLOWED_CATEGORIES)
    if unknown_categories:
        issues.append(f"unknown categories: {', '.join(unknown_categories)}")
    combined_text = " ".join([plan.target_type, *plan.categories, plan.notes]).lower()
    if any(word in combined_text for word in BLOCKED_WORDS):
        issues.append("plan mentions blocked live-system or harmful activity")
    return issues


if __name__ == "__main__":
    example = LabPlan(
        lab_id="LAB-SEC-001",
        owner="appsec-trainee",
        approver="security-lead",
        target_type="local-fixture",
        categories=("input-validation", "redaction"),
        notes="Use fictional JSON fixtures only.",
    )
    print(validate_lab_plan(example))
```

The validator is intentionally boring. It rejects missing approval, unknown categories, and words that suggest live-system testing or harmful behavior.

## ⚠️ Common Mistakes

- Treating "I own the code" as permission to test every deployed environment.
- Using real customer records because they look realistic.
- Writing a lab plan that names the tool but not the allowed target.
- Forgetting to list exclusions such as live accounts, external networks, and credentials.
- Letting a test suite grow until nobody can explain what it is allowed to touch.

## 💡 Reminder

If the lab plan cannot be reviewed by another person, the testing boundary is not clear enough.

## 🧼 Clean-Code Lens

- Keep lab validation separate from test execution.
- Use allowlists for target types and test categories.
- Make blocked behavior explicit.
- Return a list of issues instead of stopping after the first one.
- Store approval, scope, and exclusions near the tests.

## 🧪 Practice Tasks

1. Add an `expires_on` field to the lab plan and reject expired approvals.
2. Add an `excluded_targets` list and require at least one exclusion.
3. Write a small JSON fixture for a safe local lab plan.
4. Add a category called `logging-review` and explain when it is allowed.
5. Rewrite one vague lab note into a reviewable scope statement.

## ✅ Knowledge Check

1. Why should a security lab start with scope instead of tools?
2. What makes a local fixture safer than a production dataset?
3. Which fields in `LabPlan` prove authorization?
4. Why does the validator use allowlists?
5. What should happen when a plan mentions live internet testing?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: permission, boundaries, review, harm prevention
END

QUESTION 2
BEGIN
  CONSIDER: fictional data, repeatable tests, no customer exposure
END

QUESTION 3
BEGIN
  CONSIDER: owner, approver, lab_id, notes
END

QUESTION 4
BEGIN
  CONSIDER: fail closed, expected categories, safer review
END

QUESTION 5
BEGIN
  CONSIDER: reject plan, clarify authorization, use training-only target
END
```

## 🔗 Resources

- [Python 3.14 `json`](https://docs.python.org/3.14/library/json.html)
- [Python 3.14 `dataclasses`](https://docs.python.org/3.14/library/dataclasses.html)
- [Python 3.14 `pathlib`](https://docs.python.org/3.14/library/pathlib.html)
- [NIST SP 800-115: Technical Guide to Information Security Testing and Assessment](https://csrc.nist.gov/pubs/sp/800/115/final)
- [OWASP Web Security Testing Guide](https://owasp.org/www-project-web-security-testing-guide/)

## 🧭 Takeaways

- Authorization is part of the technical design.
- Safe labs use fictional local data and clear exclusions.
- A small validator can prevent vague or risky test plans.
- Defensive security tests should be explainable before they are executable.

