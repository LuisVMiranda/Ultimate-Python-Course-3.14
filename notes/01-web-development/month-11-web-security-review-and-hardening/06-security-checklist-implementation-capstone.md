# Security Checklist Implementation Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Plan a security-hardening pass for a small Python web app.
- Combine threat modeling, output encoding, safe data access, auth review, and regression tests.
- Build a checklist that records evidence instead of vague promises.
- Explain educational limits and production follow-up work.
- Present security work as credible portfolio evidence.

## 🧠 Layman Explanation

This capstone is a safety inspection with receipts. You choose a small app, inspect its risky doors and windows, fix the highest-impact problems, and record proof that the fixes work.

> Key mental model: a professional security checklist links each risk to a control, a test, and a remaining limitation.

The goal is not to claim the app is perfectly secure. The goal is to show disciplined, honest hardening.

## 🌍 Why This Matters

Security work becomes visible in real jobs through review notes, tickets, tests, pull requests, release checklists, and incident follow-ups. Developers who can explain risks and evidence clearly are easier to trust with important backend work.

For a portfolio, this capstone can turn a simple notes or task app into a stronger story: "I reviewed realistic web risks, hardened the app, and proved key controls with tests."

## 📚 Concept Walkthrough

| Capstone File | Responsibility |
|---|---|
| `SECURITY_REVIEW.md` | Threat model, checklist, evidence, residual risk |
| `app/rendering.py` | Escaped HTML rendering and security headers |
| `app/redirects.py` | Local-only redirect helper |
| `app/repositories.py` | Parameterized queries and ownership checks |
| `app/sessions.py` | Signed session parsing and expiration checks |
| `tests/test_security.py` | Regression tests for hardening behavior |
| `README.md` | Portfolio explanation and production caveats |

Keep the capstone small enough to finish carefully. A shallow review of a huge app teaches less than a precise review of a focused app.

## 💻 Code Example

This example generates a checklist report from concrete review items. A real capstone should pair this report with code changes and tests.

```python
from dataclasses import dataclass
from enum import Enum


class ReviewStatus(Enum):
    PASS = "pass"
    NEEDS_WORK = "needs work"
    NOT_APPLICABLE = "not applicable"


@dataclass(frozen=True)
class ChecklistItem:
    area: str
    risk: str
    control: str
    evidence: str
    status: ReviewStatus
    residual_risk: str


def format_checklist(items: list[ChecklistItem]) -> str:
    lines = [
        "# Security Review Checklist",
        "",
        "| Area | Risk | Control | Evidence | Status | Residual Risk |",
        "|---|---|---|---|---|---|",
    ]
    for item in items:
        lines.append(
            f"| {item.area} | {item.risk} | {item.control} | "
            f"{item.evidence} | {item.status.value} | {item.residual_risk} |"
        )
    return "\n".join(lines)


def capstone_items() -> list[ChecklistItem]:
    return [
        ChecklistItem(
            area="Output encoding",
            risk="Stored note titles could become HTML.",
            control="Escape title and body text before rendering.",
            evidence="tests/test_security.py::test_note_title_is_escaped",
            status=ReviewStatus.PASS,
            residual_risk="Inline JavaScript remains out of scope for this app.",
        ),
        ChecklistItem(
            area="Data access",
            risk="Users could request another user's note id.",
            control="Load notes by id and owner id together.",
            evidence="tests/test_security.py::test_other_user_note_is_not_returned",
            status=ReviewStatus.PASS,
            residual_risk="Production audit logging is not implemented.",
        ),
        ChecklistItem(
            area="Sessions",
            risk="Client could tamper with session data.",
            control="Verify signed session payloads and expiration.",
            evidence="tests/test_security.py::test_tampered_session_is_rejected",
            status=ReviewStatus.PASS,
            residual_risk="Secret rotation requires deployment infrastructure.",
        ),
    ]


if __name__ == "__main__":
    print(format_checklist(capstone_items()))
```

The report is only useful if the evidence names real tests or review steps. A checklist with no evidence is just a wish list.

## ⚠️ Common Mistakes

- Trying to harden every possible issue in one pass.
- Marking an item as passed without linking evidence.
- Writing controls that are too vague to test.
- Ignoring authorization because authentication already exists.
- Forgetting logs, redirects, and error messages.
- Claiming production readiness without HTTPS, secret management, monitoring, backups, dependency review, and framework hardening.

## 💡 Reminder

A good checklist says what was checked, how it was proven, and what remains.

## 🧼 Clean-Code Lens

- Keep hardening helpers small and named after their security contract.
- Prefer one test file section per risk area.
- Avoid clever abstractions during security remediation.
- Keep public error messages generic and internal evidence specific.
- Make residual-risk notes direct enough for another developer to act on.

## 🧪 Practice Tasks

1. Choose one previous web app as the capstone base.
2. Create `SECURITY_REVIEW.md` with assets, actors, boundaries, and checklist items.
3. Add escaped rendering and security headers to HTML responses.
4. Add a local-only redirect helper for login or post-save redirects.
5. Review repository functions for parameterized values, allowlisted structure, and ownership checks.
6. Add session tampering, expiration, and authorization tests.
7. Write a README section explaining production controls still missing.

## ✅ Knowledge Check

1. What three things should every checklist item connect?
2. Why should a capstone hardening pass stay focused?
3. Why is residual risk part of professional documentation?
4. What is a credible portfolio claim for this capstone?
5. What production controls should not be faked in a standard-library learning app?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: risk, control, evidence
  CONSIDER: focused scope produces real proof
  CONSIDER: honest handoff and future work
  CONSIDER: reviewed, hardened, tested, documented
  WATCH: HTTPS, secret rotation, monitoring, dependency scanning, framework middleware
END
```

## 🔗 Resources

- [Official Python documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python documentation: enum](https://docs.python.org/3.14/library/enum.html)
- [Official Python documentation: unittest](https://docs.python.org/3.14/library/unittest.html)
- [OWASP Secure Coding Practices Quick Reference Guide](https://owasp.org/www-project-secure-coding-practices-quick-reference-guide/)
- [OWASP Application Security Verification Standard](https://owasp.org/www-project-application-security-verification-standard/)

## 🧭 Takeaways

- Security hardening should produce code changes, tests, and written evidence.
- A useful checklist links risks to controls and proof.
- Honest production caveats make a portfolio project more credible, not weaker.
