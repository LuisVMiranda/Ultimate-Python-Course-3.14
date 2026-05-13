# Release Plans, Environments, And Approval Gates

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Build a release plan that separates service, version, environment, mode, and approval.
- Explain why production apply mode needs a stronger gate than staging preview mode.
- Validate release inputs without reading secrets or touching real services.
- Write approval rules that are easy to test.

## 🧠 Layman Explanation

A release plan is like a travel itinerary for software. It says what is moving, where it is going, what route it should take, and who must approve the trip. Without the itinerary, someone may board the wrong train.

> Key mental model: an approval gate is a deliberate pause that turns "can run" into "should run now."

Approval gates do not have to be complicated. For beginner deployment tools, a clear flag, a known environment, and a required approval token can teach the core habit.

## 🌍 Why This Matters

Operational mistakes often come from missing boundaries: a staging script points to production, a developer assumes a version was approved, or a CLI applies changes when the operator only expected a preview. Good release plans reduce ambiguity.

In real teams, approvals may come from pull requests, change tickets, deployment windows, ChatOps commands, or incident commanders. In this course, we model the same idea locally with plain data and tests.

## 📚 Concept Walkthrough

| Plan Field | Why It Exists | Example Rule |
|---|---|---|
| `service` | Names the thing being released | Must be a short safe identifier |
| `version` | Pins the artifact | Must not be `latest` for production |
| `environment` | Defines blast radius | `dev`, `staging`, or `production` |
| `mode` | Separates preview from mutation | `plan` is default, `apply` is explicit |
| `approval` | Records human intent | Required for production apply |
| `rollback_version` | Gives a return path | Required for production |

An approval gate should be narrow and auditable. It should not ask for a real secret in a lesson. It should prove that the operator intentionally crossed a boundary.

## 💻 Code Example

```python
from dataclasses import dataclass


ALLOWED_ENVIRONMENTS = {"dev", "staging", "production"}


@dataclass(frozen=True)
class ReleasePlan:
    service: str
    version: str
    environment: str
    mode: str = "plan"
    approval: str = ""
    rollback_version: str = ""


def validate_plan(plan: ReleasePlan) -> list[str]:
    errors: list[str] = []
    if not plan.service.replace("-", "").isalnum():
        errors.append("service must use letters, numbers, and hyphens")
    if plan.environment not in ALLOWED_ENVIRONMENTS:
        errors.append("environment must be dev, staging, or production")
    if plan.mode not in {"plan", "apply"}:
        errors.append("mode must be plan or apply")
    if plan.environment == "production" and plan.version == "latest":
        errors.append("production releases must use a pinned version")
    if plan.environment == "production" and not plan.rollback_version:
        errors.append("production releases need a rollback version")
    if plan.environment == "production" and plan.mode == "apply":
        expected = f"APPROVE-{plan.service}-{plan.version}"
        if plan.approval != expected:
            errors.append("production apply requires an exact approval token")
    return errors


candidate = ReleasePlan(
    service="orders-api",
    version="2026.05.04",
    environment="production",
    mode="plan",
    rollback_version="2026.04.28",
)

print(validate_plan(candidate))
```

The approval token is not a password. It is a confirmation phrase that proves the operator intended this exact service and version.

## ⚠️ Common Mistakes

- Letting `apply` be the default mode.
- Accepting `latest` or another moving label for production.
- Validating only the environment and ignoring rollback readiness.
- Treating approval text as a secret and then accidentally logging it.
- Hiding validation errors behind a generic "failed" message.

## 💡 Reminder

Validation should say what is wrong before the script decides whether it can continue.

## 🧼 Clean-Code Lens

- Return a list of validation errors so tests can inspect every rule.
- Keep approval-token construction deterministic and reviewable.
- Keep real credentials out of approval examples.
- Store environment names in one allowlist.
- Prefer positive checks over nested `if` pyramids.

## 🧪 Practice Tasks

1. Add a rule that blocks production deployment outside a named change window.
2. Add `region` to `ReleasePlan` and allow only two fake regions.
3. Write two invalid plans and list all validation errors each should produce.
4. Explain why `latest` is convenient but dangerous for production rollback.

## ✅ Knowledge Check

1. Why should `plan` mode be the default?
2. What makes an approval token different from a deployment secret?
3. Why does production need a rollback version?
4. Why should validation return specific errors?
5. What can go wrong if environment names are free-form strings?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: default safety, explicit apply, reviewable intent
  CONSIDER: rollback version, pinned artifact, environment allowlist
  WATCH: approval text is not a credential
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 documentation: argparse](https://docs.python.org/3.14/library/argparse.html)
- [Google SRE Book: Release Engineering](https://sre.google/sre-book/release-engineering/)

## 🧭 Takeaways

- A release plan turns deployment intent into structured data.
- Production apply mode should require exact, reviewable approval.
- Validation is a safety feature, not just a convenience.

