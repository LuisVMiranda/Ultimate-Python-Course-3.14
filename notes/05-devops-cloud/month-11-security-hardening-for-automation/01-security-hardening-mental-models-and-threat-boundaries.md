# Security Hardening Mental Models and Threat Boundaries

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain security hardening in everyday language.
- Map an automation script into assets, actions, inputs, and privileges.
- Classify common DevOps automation risks without panic or guesswork.
- Write a small local risk summary for review.

## 🧠 Layman Explanation

Security hardening is like checking a workshop before someone uses power tools. You ask: what can this tool touch, who can use it, what happens if it slips, and what evidence will show what happened?

For Python automation, the tool might read files, call a cloud API, run a command, create a ZIP, or update a server tag. Hardening means reducing the damage a mistake can cause.

> Key mental model: hardening is not fear; it is reducing unnecessary power before automation runs.

## 🌍 Why This Matters

DevOps scripts often sit near sensitive systems: production logs, credentials, deployment targets, cloud accounts, incident evidence, and CI permissions. A beginner script that works on one laptop can become risky when it runs in CI or under a privileged service account.

Professional teams expect automation to be reviewable. A good review says what the script can touch, what it refuses to touch, what it logs, and how a test proves the boundary.

## 📚 Concept Walkthrough

| Idea | Plain Meaning | DevOps Example |
|---|---|---|
| Asset | Something worth protecting | Secret token, log bundle, cloud account, release artifact |
| Entry point | Where input enters | CLI flags, environment variables, JSON files, webhooks |
| Privilege | What the script is allowed to do | Read-only list, write tags, restart service, delete resource |
| Threat | A realistic bad outcome | Secret leak, wrong target, broad delete, shell injection |
| Control | A protective habit | Allowlist, dry-run, timeout, redaction, least privilege |

## 💻 Code Example

```python
from __future__ import annotations

import json
import unittest
from dataclasses import dataclass


@dataclass(frozen=True)
class AutomationSurface:
    name: str
    inputs: tuple[str, ...]
    actions: tuple[str, ...]
    writes_to: tuple[str, ...]
    uses_shell: bool
    reads_secrets: bool
    permission_scope: str


def classify_surface(surface: AutomationSurface) -> dict[str, object]:
    findings: list[str] = []
    controls: list[str] = []

    if surface.reads_secrets:
        findings.append("handles sensitive values")
        controls.extend(["redact logs", "avoid printing environment dumps"])
    if surface.uses_shell:
        findings.append("runs a child process")
        controls.extend(["avoid shell=True", "use argument lists", "set timeouts"])
    if surface.permission_scope in {"admin", "owner", "wildcard"}:
        findings.append("permission scope is too broad")
        controls.append("replace with task-specific role")
    if any(action in {"delete", "restart", "deploy", "write"} for action in surface.actions):
        findings.append("can change operational state")
        controls.extend(["require dry-run", "write audit evidence"])
    if not surface.writes_to:
        controls.append("keep read-only behavior explicit")

    risk = "high" if len(findings) >= 3 else "medium" if findings else "low"
    return {
        "name": surface.name,
        "risk": risk,
        "findings": findings,
        "recommended_controls": sorted(set(controls)),
    }


def render_summary(surfaces: list[AutomationSurface]) -> str:
    reviewed = [classify_surface(surface) for surface in surfaces]
    return json.dumps({"reviewed": reviewed}, indent=2, sort_keys=True)


class HardeningMentalModelTests(unittest.TestCase):
    def test_high_risk_surface_gets_controls(self) -> None:
        surface = AutomationSurface(
            name="deploy-helper",
            inputs=("branch", "environment"),
            actions=("deploy", "restart"),
            writes_to=("release-log",),
            uses_shell=True,
            reads_secrets=True,
            permission_scope="admin",
        )
        result = classify_surface(surface)
        self.assertEqual(result["risk"], "high")
        self.assertIn("avoid shell=True", result["recommended_controls"])
        self.assertIn("require dry-run", result["recommended_controls"])

    def test_read_only_surface_stays_low_risk(self) -> None:
        surface = AutomationSurface(
            name="inventory-report",
            inputs=("region",),
            actions=("read",),
            writes_to=(),
            uses_shell=False,
            reads_secrets=False,
            permission_scope="read-only",
        )
        result = classify_surface(surface)
        self.assertEqual(result["risk"], "low")


if __name__ == "__main__":
    unittest.main()
```

This example does not pretend to be a full security scanner. It teaches the first professional habit: name the surfaces before debating fixes.

## ⚠️ Common Mistakes

- Saying "it is internal" as a reason to skip boundaries.
- Treating secrets, files, commands, and permissions as separate topics when one script often touches all of them.
- Giving a CI job admin permissions because the narrow permission failed once.
- Logging raw input to debug faster and then forgetting the log exists.
- Writing a risk report with vague labels but no evidence.

## 💡 Reminder

Start a hardening review by asking what the automation can read, write, execute, and expose.

## 🧼 Clean-Code Lens

- Keep risk classification data-driven instead of burying it in comments.
- Use clear names like `reads_secrets` and `permission_scope`.
- Return structured findings that tests can inspect.
- Separate risk detection from report formatting.
- Keep the first review simple enough for a teammate to challenge.

## 🧪 Practice Tasks

1. Add a `network_access` field and classify networked automation as at least medium risk.
2. Add a finding for scripts that write outside a project output folder.
3. Add a Markdown renderer for the JSON summary.
4. Create three sample surfaces from earlier DevOps months.
5. Add a test for an automation surface that is read-only but reads secrets.

## ✅ Knowledge Check

1. What is the difference between an asset and an entry point?
2. Why is `admin` permission a hardening concern even if the script is correct today?
3. Which controls does the example recommend for child processes?
4. Why does the function return structured data instead of only printing text?
5. What makes a dry-run control useful for state-changing automation?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: protected thing, input source, least privilege, subprocess controls
  CONSIDER: structured findings, tests, reviewable evidence, dry-run before apply
  WATCH: do not claim risk is zero just because a script is internal
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: subprocess security considerations](https://docs.python.org/3.14/library/subprocess.html#security-considerations)
- [Official Python 3.14 documentation: json](https://docs.python.org/3.14/library/json.html)
- [OWASP Cheat Sheet Series: Secrets Management](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html)

## 🧭 Takeaways

- Hardening begins with naming what automation can touch.
- Least privilege is easier when risks are visible.
- A small structured review is better than a vague security warning.
