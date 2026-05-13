# 01 - Threat Modeling Mental Models and Defensive Scope

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain threat modeling in plain language.
- Distinguish threat modeling from scanning, exploitation, and incident response.
- Define an approved defensive scope for a Python application review.
- Identify sensitive information inside architecture notes and review documents.
- Use a small Python helper to turn scope notes into a structured review checklist.

## 🧠 Layman Explanation

Threat modeling is asking, "What could go wrong here, and what should we do before it does?" It is like walking through a building plan before construction and marking where doors, locks, cameras, and emergency exits need attention.

In software, the "building" is the application. The "doors" are entry points such as forms, API routes, files, scheduled jobs, and admin tools. The "valuable rooms" are assets such as user data, money-like records, tokens, logs, and operational control.

> Mental model: threat modeling is a safety review for a design, not a permission slip to attack a system.

## 🌍 Why This Matters

Professional teams use threat modeling to catch expensive security mistakes early. A developer who can describe risks before writing code helps product, engineering, security, operations, and compliance teams make better decisions.

This lesson keeps the work defensive. You will not scan networks, bypass controls, guess passwords, or probe real systems. You will document assumptions, entry points, data, and possible failure paths so a team can improve its design.

## 📚 Concept Walkthrough

| Term | Plain Meaning | Python App Example |
|---|---|---|
| Threat model | Organized view of what could go wrong | A document for a Flask-like notes app |
| Asset | Something worth protecting | User notes, session cookies, API keys |
| Actor | Person or system interacting with the app | Anonymous visitor, logged-in user, admin |
| Entry point | Place where data enters | Login form, JSON API, file upload |
| Trust boundary | Place where trust changes | Browser input entering server code |
| Control | Protection or check | Authentication, validation, logging, rate limit |
| Assumption | Belief that must remain true | "Only staff can access admin routes" |

Threat modeling is useful even before the final framework is chosen. You can model a feature, a script, a background worker, or a whole service.

## 💻 Code Example

```python
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ScopeItem:
    name: str
    owner: str
    in_scope: bool
    reason: str


def review_scope(items: list[ScopeItem]) -> list[str]:
    notes: list[str] = []
    for item in items:
        status = "IN SCOPE" if item.in_scope else "OUT OF SCOPE"
        if not item.name.strip() or not item.owner.strip():
            raise ValueError("scope items need a name and owner")
        notes.append(f"{status}: {item.name} | owner={item.owner} | reason={item.reason}")
    return notes


if __name__ == "__main__":
    sample = [
        ScopeItem("login form", "web team", True, "accepts untrusted credentials"),
        ScopeItem("production password reset system", "identity team", False, "not authorized for this training review"),
    ]
    print("\n".join(review_scope(sample)))
```

This code models a review habit: write down what is included, what is excluded, who owns it, and why. That prevents a beginner threat model from becoming an uncontrolled investigation.

## ⚠️ Common Mistakes

- Treating threat modeling as the same thing as hacking a system.
- Skipping scope because the application feels small.
- Forgetting that architecture notes can reveal sensitive systems and roles.
- Writing dramatic claims such as "this is exploitable" without evidence.
- Modeling only attackers and ignoring accidental failures or misuse.
- Leaving out who owns the final mitigation work.

## 💡 Reminder

The first security control in a threat model is scope discipline.

## 🧼 Clean-Code Lens

- Keep review data structured with clear fields.
- Validate names, owners, and scope decisions before producing reports.
- Separate evidence from opinions.
- Prefer neutral terms such as "review needed" and "control missing."
- Keep training examples local and fictional unless you have written authorization.

## 🧪 Practice Tasks

1. Add a `data_classification` field to `ScopeItem`.
2. Write three in-scope items for a personal notes app.
3. Write two out-of-scope items and explain why they are excluded.
4. Convert the output into Markdown bullets.
5. Add a check that every in-scope item has an owner.

## ✅ Knowledge Check

1. What is the main purpose of threat modeling?
2. Why does a threat model need explicit scope?
3. How is threat modeling different from scanning?
4. Why can architecture notes be sensitive?
5. What makes neutral review language safer than dramatic claims?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  CONSIDER: design review, what can go wrong, controls, early decisions
END

CHECK 2
BEGIN
  CONSIDER: authorization, focus, owner, boundaries
END

CHECK 3
BEGIN
  CONSIDER: documentation versus probing, no live testing, no exploitation
END

CHECK 4
BEGIN
  CONSIDER: assets, roles, entry points, internal assumptions
END

CHECK 5
BEGIN
  CONSIDER: evidence, collaboration, false certainty, review next step
END
```

## 🔗 Resources

- [Python 3.14 `dataclasses`](https://docs.python.org/3.14/library/dataclasses.html)
- [Python 3.14 `typing`](https://docs.python.org/3.14/library/typing.html)
- [OWASP Threat Modeling Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Threat_Modeling_Cheat_Sheet.html)
- [OWASP Threat Modeling Process](https://owasp.org/www-community/Threat_Modeling_Process)

## 🧭 Takeaways

- Threat modeling is a defensive design review.
- Scope protects the learner, the team, and the system being reviewed.
- A useful model turns uncertainty into explicit questions and action items.
