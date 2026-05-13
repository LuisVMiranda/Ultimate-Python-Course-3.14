# 01 - Capstone Scope, Ethics, and Portfolio Requirements

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Define a cybersecurity capstone that is defensive, authorized, and portfolio-ready.
- Explain what the project must refuse to do.
- Turn vague security ideas into scoped requirements.
- Validate capstone plans before writing or running automation.
- Describe project limitations without weakening the portfolio story.

## 🧠 Layman Explanation

A strong cybersecurity portfolio project is like a supervised safety inspection. It has a written work order, checks only approved areas, records what it saw, and avoids exposing private details.

The goal is not to look dangerous. The goal is to look trustworthy.

> Mental model: a professional security project is impressive because it has boundaries, evidence, and restraint.

## 🌍 Why This Matters

Hiring teams do not need beginners to publish exploit tools. They need proof that a learner can build useful defensive automation, respect authorization, protect sensitive data, and communicate risk clearly.

This capstone should show:

- Defensive intent.
- Safe local fixtures.
- Bounded file access.
- Redacted reporting.
- Tests for security-sensitive behavior.
- Clear documentation for reviewers.

## 📚 Concept Walkthrough

| Requirement | Plain Meaning | Portfolio Signal |
|---|---|---|
| Authorization | Someone approved the exact scope | You understand legal and ethical boundaries |
| Local fixtures | The tool uses fake training data | You can practice without risking real systems |
| Refusal rules | The tool blocks unsafe work | You design guardrails, not just features |
| Evidence | Reports show what was checked | Reviewers can trust your claims |
| Limitations | The README says what is out of scope | You communicate like an engineer |

## 💻 Code Example

```python
from __future__ import annotations

from dataclasses import dataclass


ALLOWED_PROJECT_TYPES = {"local-evidence-review", "secure-config-review", "training-log-review"}
BLOCKED_WORDS = {"production", "internet", "credential-guessing", "exploit", "denial-of-service"}


@dataclass(frozen=True)
class CapstonePlan:
    project_id: str
    project_type: str
    owner: str
    approver: str
    objective: str
    data_source: str
    refusal_notes: str


def validate_capstone_plan(plan: CapstonePlan) -> list[str]:
    issues: list[str] = []
    if not plan.project_id.startswith("CAP-"):
        issues.append("project id must start with CAP-")
    if plan.project_type not in ALLOWED_PROJECT_TYPES:
        issues.append("project type must be defensive and local")
    if not plan.owner.strip():
        issues.append("owner is required")
    if not plan.approver.strip():
        issues.append("approver is required")
    combined_scope = " ".join([plan.objective, plan.data_source, plan.refusal_notes]).lower()
    if any(word in combined_scope for word in BLOCKED_WORDS):
        issues.append("scope mentions blocked activity")
    if "fictional" not in combined_scope and "local" not in combined_scope:
        issues.append("scope must identify local or fictional data")
    return issues


def portfolio_summary(plan: CapstonePlan) -> str:
    issues = validate_capstone_plan(plan)
    status = "READY" if not issues else "REVISE"
    return f"{plan.project_id}: {status} - {plan.project_type}"


if __name__ == "__main__":
    plan = CapstonePlan(
        project_id="CAP-SEC-1201",
        project_type="local-evidence-review",
        owner="learner",
        approver="course-mentor",
        objective="Review fictional local evidence files and produce redacted findings.",
        data_source="Local training fixture only.",
        refusal_notes="Refuses network activity, password attempts, and real user data.",
    )
    print(portfolio_summary(plan))
    print(validate_capstone_plan(plan))
```

The validator is intentionally simple. It teaches the habit: define safe scope before building automation.

## ⚠️ Common Mistakes

- Choosing a capstone that depends on scanning public targets.
- Writing "for education only" while still including harmful behavior.
- Using real logs, screenshots, tokens, emails, or customer examples.
- Skipping approval fields because the project is "only local."
- Describing limitations as weakness instead of professionalism.

## 💡 Reminder

The safest portfolio project is not small; it is controlled, repeatable, and useful.

## 🧼 Clean-Code Lens

- Store scope decisions in structured data.
- Validate the plan before doing work.
- Keep refusal words explicit and easy to review.
- Return issue lists instead of printing from validation logic.
- Make the project easy to explain in one paragraph.

## 🧪 Practice Tasks

1. Add an allowed project type for `dependency-risk-review`.
2. Add a rule that requires the objective to mention a report.
3. Create one invalid plan and list the validation issues.
4. Write a short portfolio paragraph for the valid plan.
5. Add a refusal note for shell command execution.

## ✅ Knowledge Check

1. Why should the project validate scope before collecting evidence?
2. What makes local fictional fixtures safer than real company data?
3. Why is a refusal list useful in a portfolio project?
4. Which fields prove the project has ownership and approval?
5. Why should limitations appear in the README?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: authorization, fail closed, legal boundary, privacy
END

QUESTION 2
BEGIN
  CONSIDER: no real users, deterministic data, safe sharing
END

QUESTION 3
BEGIN
  CONSIDER: explicit guardrails, reviewer trust, misuse prevention
END

QUESTION 4
BEGIN
  CONSIDER: owner, approver, project_id, objective
END

QUESTION 5
BEGIN
  CONSIDER: honest scope, professional communication, no overclaiming
END
```

## 🔗 Resources

- [Python 3.14 `dataclasses`](https://docs.python.org/3.14/library/dataclasses.html)
- [OWASP Secure Coding Practices Quick Reference Guide](https://owasp.org/www-project-secure-coding-practices-quick-reference-guide/)
- [NIST SP 800-61 Rev. 2](https://csrc.nist.gov/pubs/sp/800/61/r2/final)

## 🧭 Takeaways

- A defensive capstone starts with scope, not code.
- Portfolio value comes from safe design and reviewable evidence.
- Refusal rules are part of the feature set.
- Honest limitations make the project more credible.
