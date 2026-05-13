# 02 - Assets, Actors, and Abuse Cases

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Identify assets that a Python app must protect.
- Distinguish actors from roles, services, and attackers.
- Write abuse cases without turning them into instructions.
- Connect assets and actors to defensive controls.
- Use Python to validate a small asset-and-abuse-case inventory.

## 🧠 Layman Explanation

An asset is something the app should protect. An actor is someone or something that interacts with the app. An abuse case is a short story about how the app could be misused.

For example, in a job application tracker, resumes are assets, applicants and recruiters are actors, and "a logged-in user tries to view another applicant's resume" is an abuse case.

> Mental model: assets tell you what matters, actors tell you who can touch it, and abuse cases tell you where design promises can fail.

## 🌍 Why This Matters

Security reviews often fail when teams jump straight to tools. Before choosing controls, a team needs to know what data matters, who interacts with it, and what wrong behavior must be prevented or detected.

This skill helps Python developers write safer requirements, better tests, clearer authorization rules, and more useful review tickets.

## 📚 Concept Walkthrough

| Item | Good Question | Example |
|---|---|---|
| Asset | What would hurt if exposed, changed, lost, or abused? | User profile, invoice, API token |
| Actor | Who or what interacts with the system? | Anonymous visitor, user, admin, scheduler |
| Abuse case | What unwanted action should the design resist? | User edits another user's record |
| Control idea | What protection might reduce the risk? | Ownership check, audit log, rate limit |
| Evidence | How will we know the control exists? | Test, code review note, configuration |

Abuse cases should be specific enough to guide defense but not written as step-by-step attack instructions.

## 💻 Code Example

```python
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Asset:
    asset_id: str
    name: str
    classification: str
    owner: str


@dataclass(frozen=True)
class AbuseCase:
    case_id: str
    actor: str
    target_asset_id: str
    scenario: str
    control_idea: str


ALLOWED_CLASSIFICATIONS = {"public", "internal", "confidential", "restricted"}


def validate_assets_and_abuse_cases(assets: list[Asset], cases: list[AbuseCase]) -> list[str]:
    asset_ids = {asset.asset_id for asset in assets}
    if len(asset_ids) != len(assets):
        raise ValueError("asset IDs must be unique")

    findings: list[str] = []
    for asset in assets:
        if asset.classification not in ALLOWED_CLASSIFICATIONS:
            findings.append(f"{asset.asset_id}: unsupported classification")
        if not asset.owner.strip():
            findings.append(f"{asset.asset_id}: missing owner")

    for case in cases:
        if case.target_asset_id not in asset_ids:
            findings.append(f"{case.case_id}: target asset is not listed")
        if not case.control_idea.strip():
            findings.append(f"{case.case_id}: missing control idea")
        if len(case.scenario) > 180:
            findings.append(f"{case.case_id}: scenario should be concise and review-friendly")
    return findings


if __name__ == "__main__":
    assets = [Asset("A1", "user session cookie", "restricted", "web team")]
    cases = [
        AbuseCase(
            "AB1",
            "anonymous visitor",
            "A1",
            "Visitor attempts to reuse or tamper with another user's session.",
            "Use signed cookies, expiration, and server-side authorization checks.",
        )
    ]
    print(validate_assets_and_abuse_cases(assets, cases) or ["inventory ready for review"])
```

The validator does not decide whether the app is secure. It checks whether the review inventory is complete enough for a human conversation.

## ⚠️ Common Mistakes

- Listing servers and libraries but forgetting user data.
- Treating every actor as an attacker.
- Writing abuse cases as exploit recipes.
- Forgetting non-human actors such as scheduled jobs and third-party APIs.
- Leaving asset ownership blank.
- Adding controls without evidence that they exist or are planned.

## 💡 Reminder

Threat modeling is strongest when it connects each concern to a named asset, actor, and control idea.

## 🧼 Clean-Code Lens

- Use IDs so assets and abuse cases can cross-reference each other.
- Validate classifications with an allowlist.
- Keep scenarios concise and non-instructional.
- Keep security review outputs readable by product and engineering teammates.
- Treat asset inventories as sensitive internal documents.

## 🧪 Practice Tasks

1. Add an `evidence_needed` field to `AbuseCase`.
2. Create three assets for a file upload feature.
3. Write one abuse case for a scheduled background job.
4. Add a validation rule that confidential assets need an owner.
5. Convert validation findings into JSON.

## ✅ Knowledge Check

1. What is the difference between an asset and an actor?
2. Why should abuse cases avoid step-by-step exploitation details?
3. Why is asset classification useful?
4. What is a non-human actor in a Python app?
5. Why should each abuse case include a control idea?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  CONSIDER: thing protected, entity interacting, data versus role
END

CHECK 2
BEGIN
  CONSIDER: defensive purpose, misuse limits, safe communication
END

CHECK 3
BEGIN
  CONSIDER: sensitivity, priority, access control, retention
END

CHECK 4
BEGIN
  CONSIDER: worker, scheduler, webhook sender, API client
END

CHECK 5
BEGIN
  CONSIDER: mitigation, review ticket, engineering action
END
```

## 🔗 Resources

- [Python 3.14 `dataclasses`](https://docs.python.org/3.14/library/dataclasses.html)
- [Python 3.14 `json`](https://docs.python.org/3.14/library/json.html)
- [OWASP Threat Modeling Process: assets, trust levels, and entry points](https://owasp.org/www-community/Threat_Modeling_Process)
- [OWASP Threat Modeling Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Threat_Modeling_Cheat_Sheet.html)

## 🧭 Takeaways

- Assets, actors, and abuse cases form the first practical threat-model inventory.
- Good abuse cases guide defense without teaching misuse.
- IDs, classifications, owners, and control ideas make review work traceable.
