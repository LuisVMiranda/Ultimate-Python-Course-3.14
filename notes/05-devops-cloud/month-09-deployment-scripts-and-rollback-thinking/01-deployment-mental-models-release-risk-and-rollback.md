# Deployment Mental Models, Release Risk, And Rollback

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain deployment, release, promotion, rollback, and blast radius in everyday language.
- Classify release changes by operational risk.
- Describe why a deployment script should produce reviewable evidence.
- Avoid common deployment habits that make failures harder to reverse.

## 🧠 Layman Explanation

A deployment is like changing a tire while the car may still need to move. You want the right part, the right place, the right tools, a lookout watching for danger, and a way to put the old part back if the new one fails.

> Key mental model: a professional deployment is not just "copy new code"; it is a controlled change with a known escape route.

In DevOps work, the escape route is often called a rollback. A rollback returns a service to a previous working version or disables the risky change while the team investigates.

## 🌍 Why This Matters

Real teams deploy under pressure. A customer bug may need a fast fix, a security patch may be urgent, or a product release may have a strict deadline. Rushed deployment scripts can leak secrets, target the wrong environment, skip health checks, or leave no record of what changed.

Python is useful here because it can glue together release metadata, CI artifacts, health checks, environment rules, and reports. The risky part is that Python can also automate mistakes quickly. That is why this month keeps examples fake-targeted and review-first.

## 📚 Concept Walkthrough

| Idea | Plain Meaning | Professional Use |
|---|---|---|
| Artifact | The build output you intend to release | Wheel, container image tag, ZIP bundle, or static site package |
| Environment | The place receiving the change | Development, staging, or production |
| Promotion | Moving the same artifact toward a more important environment | Staging-tested image promoted to production |
| Blast radius | How much damage a failed change can cause | One worker, one region, or every customer |
| Rollback | The prepared path back to a safer state | Restore previous version, disable flag, or revert config |
| Evidence | A record of what happened | JSON plan, logs, health result, rollback note |

Deployment thinking starts before running a command. A small release helper should ask:

- What exact version is being released?
- Where is it going?
- Who approved it?
- What checks must pass?
- What will we do if checks fail?
- What evidence will a teammate need later?

## 💻 Code Example

This example classifies release risk from plain metadata. It does not deploy anything.

```python
from dataclasses import dataclass


@dataclass(frozen=True)
class ReleaseChange:
    service: str
    version: str
    environment: str
    changes_database: bool = False
    changes_secrets: bool = False
    customer_facing: bool = True


def classify_release(change: ReleaseChange) -> str:
    score = 0
    if change.environment == "production":
        score += 2
    if change.customer_facing:
        score += 1
    if change.changes_database:
        score += 3
    if change.changes_secrets:
        score += 3

    if score >= 5:
        return "high"
    if score >= 2:
        return "medium"
    return "low"


example = ReleaseChange(
    service="billing-api",
    version="2026.05.04",
    environment="production",
    changes_database=True,
)

print(classify_release(example))
```

The function is intentionally boring. Boring is good in deployment code. Risk classification should be easy for a teammate to review.

## ⚠️ Common Mistakes

- Treating deployment as a single command instead of a workflow.
- Deploying a different artifact to production than the one tested in staging.
- Storing rollback notes in chat only, where they disappear from the release evidence.
- Printing secrets, full hostnames, customer identifiers, or private paths into logs.
- Making apply mode the default behavior.

## 💡 Reminder

Default deployment automation to preview mode. The safest script is the one that explains what it would do before it does it.

## 🧼 Clean-Code Lens

- Keep release metadata in a small data structure.
- Keep risk rules separate from command execution.
- Use explicit environment names instead of fuzzy booleans like `is_live`.
- Prefer simple status values a teammate can scan quickly.
- Make rollback data part of the plan, not an afterthought.

## 🧪 Practice Tasks

1. Add a `changes_permissions` field to the risk model and decide how much score it should add.
2. Create three `ReleaseChange` examples: one low risk, one medium risk, and one high risk.
3. Write a short paragraph explaining why database migrations increase rollback difficulty.
4. Sketch the evidence fields you would want after a failed production release.

## ✅ Knowledge Check

1. What is the difference between an artifact and an environment?
2. Why is promotion safer than rebuilding separately for each environment?
3. What does blast radius mean during a deployment?
4. Why should rollback instructions be prepared before apply mode?
5. What private data should a release helper avoid printing?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: artifact identity, environment target, same build promoted
  CONSIDER: blast radius, rollback path, evidence for teammates
  WATCH: secrets, hostnames, customer IDs, private paths
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 documentation: json](https://docs.python.org/3.14/library/json.html)
- [Google SRE Book: Release Engineering](https://sre.google/sre-book/release-engineering/)

## 🧭 Takeaways

- Deployment work is controlled change management.
- A rollback plan is part of the release, not a separate emergency idea.
- Python release helpers should make decisions visible before changing anything.

