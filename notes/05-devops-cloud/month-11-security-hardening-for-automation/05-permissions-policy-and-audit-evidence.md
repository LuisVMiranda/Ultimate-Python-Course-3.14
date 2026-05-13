# Permissions, Policy, and Audit Evidence

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain least privilege in everyday language.
- Compare requested actions against a small permission policy.
- Identify broad wildcard permissions.
- Write audit evidence that is useful without exposing private details.

## 🧠 Layman Explanation

Least privilege means giving a tool only the keys it needs for the current job. If a script only needs to list services, it should not also be able to delete databases.

Policies describe allowed actions. Audit evidence explains what was checked, what failed, and what should change.

> Key mental model: permissions should match the job, not the most convenient troubleshooting shortcut.

## 🌍 Why This Matters

Automation often fails at the boundary between "read" and "change." A script might start as an inventory reporter, then gain write access during debugging, and later keep that power forever.

Professional DevOps teams need reviewable permission reports. The report should show which actions are needed, which actions are excessive, and which evidence supports the recommendation.

## 📚 Concept Walkthrough

| Policy Term | Meaning | Hardening Question |
|---|---|---|
| Principal | Identity that runs automation | Which CI job, user, or service account is this? |
| Action | Operation allowed | Does the script need read, write, delete, or admin? |
| Resource | Target of the action | Is the scope one project, one bucket, or everything? |
| Wildcard | Broad match such as `*` | Can this be replaced with named actions? |
| Evidence | Review proof | What finding supports the permission change? |

## 💻 Code Example

```python
from __future__ import annotations

import json
import unittest
from dataclasses import dataclass


@dataclass(frozen=True)
class PolicyStatement:
    principal: str
    actions: tuple[str, ...]
    resources: tuple[str, ...]


@dataclass(frozen=True)
class PermissionFinding:
    principal: str
    severity: str
    message: str


def mask_principal(principal: str) -> str:
    if "@" not in principal:
        return principal[:3] + "...<masked>"
    name, domain = principal.split("@", 1)
    return f"{name[:2]}...<masked>@{domain}"


def review_policy(statement: PolicyStatement, required_actions: set[str]) -> list[PermissionFinding]:
    findings: list[PermissionFinding] = []
    action_set = set(statement.actions)
    if "*" in action_set:
        findings.append(PermissionFinding(statement.principal, "high", "wildcard action is too broad"))
    extra_actions = sorted(action_set - required_actions - {"*"})
    if extra_actions:
        findings.append(
            PermissionFinding(
                statement.principal,
                "medium",
                "unused actions: " + ", ".join(extra_actions),
            )
        )
    missing_actions = sorted(required_actions - action_set)
    if missing_actions and "*" not in action_set:
        findings.append(
            PermissionFinding(
                statement.principal,
                "low",
                "required actions missing: " + ", ".join(missing_actions),
            )
        )
    if any(resource == "*" for resource in statement.resources):
        findings.append(PermissionFinding(statement.principal, "medium", "resource wildcard needs review"))
    return findings


def render_audit_evidence(statement: PolicyStatement, findings: list[PermissionFinding]) -> str:
    payload = {
        "principal": mask_principal(statement.principal),
        "action_count": len(statement.actions),
        "resource_count": len(statement.resources),
        "findings": [
            {"severity": finding.severity, "message": finding.message}
            for finding in findings
        ],
    }
    return json.dumps(payload, indent=2, sort_keys=True)


class PermissionPolicyTests(unittest.TestCase):
    def test_wildcard_action_is_high_severity(self) -> None:
        statement = PolicyStatement("deploy-bot@example.com", ("*",), ("project:checkout",))
        findings = review_policy(statement, {"service.read"})
        self.assertEqual(findings[0].severity, "high")

    def test_unused_actions_are_reported(self) -> None:
        statement = PolicyStatement("ci-bot@example.com", ("service.read", "service.delete"), ("project:checkout",))
        findings = review_policy(statement, {"service.read"})
        self.assertIn("service.delete", findings[0].message)

    def test_audit_evidence_masks_principal_name(self) -> None:
        statement = PolicyStatement("deploy-bot@example.com", ("service.read",), ("project:checkout",))
        report = render_audit_evidence(statement, [])
        self.assertNotIn("deploy-bot@example.com", report)
        self.assertIn("@example.com", report)


if __name__ == "__main__":
    unittest.main()
```

The example uses tiny local policies so learners can practice the shape of the review. Real cloud policies are more complex, but the core question is the same: does this identity have more power than the automation needs?

## ⚠️ Common Mistakes

- Confusing "the script runs successfully" with "the permission is appropriate."
- Leaving wildcard permissions in place after debugging.
- Failing to document which actions the script actually needs.
- Publishing audit reports with full service account or user identifiers.
- Treating missing permissions and excessive permissions as the same type of finding.

## 💡 Reminder

Least privilege is a design target and a maintenance habit. Permissions drift unless someone reviews them.

## 🧼 Clean-Code Lens

- Model policies with small data objects.
- Compare actual permissions against required actions.
- Mask principal identifiers in generated reports.
- Keep severity labels consistent.
- Separate policy review from report rendering.

## 🧪 Practice Tasks

1. Add a finding for resources that include `prod` without a review note.
2. Add a `recommended_actions` field to the audit output.
3. Add a rule that detects `delete` actions.
4. Add a test for a policy that is missing a required action.
5. Add Markdown output for the same findings.

## ✅ Knowledge Check

1. What does least privilege mean for automation?
2. Why is a wildcard action usually risky?
3. Why should audit evidence mask principal identifiers?
4. What is the difference between unused and missing actions?
5. Why should required actions be listed separately from actual actions?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: only needed access, wildcard scope, masked identity
  CONSIDER: extra action vs missing action, required policy baseline
  WATCH: successful execution does not prove correct privilege
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: json](https://docs.python.org/3.14/library/json.html)
- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Google Cloud IAM overview](https://cloud.google.com/iam/docs/overview)
- [AWS IAM best practices](https://docs.aws.amazon.com/IAM/latest/UserGuide/best-practices.html)

## 🧭 Takeaways

- Permissions should match the automation job.
- Wildcards deserve review and replacement where possible.
- Good audit evidence explains the finding without exposing unnecessary identity details.
