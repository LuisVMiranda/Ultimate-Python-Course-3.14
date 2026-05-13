# 01 - Secrets Lifecycle and Defensive Scope

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain what a secret is in a Python project.
- Describe the secret lifecycle from creation to revocation.
- Identify common leak locations without touching real credentials.
- Keep beginner secret-management work defensive, local, and authorized.
- Use a small Python helper to classify fictional secret inventory records.

## 🧠 Layman Explanation

A secret is like a key to a locked room. If the key is copied into a notebook, pasted into a chat, printed in a log, or left in a public folder, the lock no longer matters.

In software, secrets include API keys, passwords, database URLs, private keys, signing keys, access tokens, session tokens, and recovery codes. The exact format changes, but the core rule is stable: a secret proves access, so it must be handled like access.

> Mental model: a secret is not just text; it is permission in text form.

## 🌍 Why This Matters

Professional Python work often connects to databases, APIs, CI/CD systems, cloud accounts, email providers, payment services, and internal tools. Those systems need credentials. A developer who can keep credentials out of source code, reports, logs, screenshots, and support bundles protects the team from expensive incidents.

This month stays defensive. You will not collect real credentials, break into systems, or test live accounts. You will use fictional local fixtures to practice the habits expected in secure development, DevOps support, application security, and compliance-aware teams.

## 📚 Concept Walkthrough

| Lifecycle Stage | Plain Meaning | Safe Python Habit |
|---|---|---|
| Create | Generate or receive the secret | Use approved managers or secure random generation for tokens |
| Store | Keep it somewhere controlled | Prefer secret managers or protected runtime config over source files |
| Use | Give it to the process that needs it | Read at the edge, pass narrow values, avoid global leaks |
| Rotate | Replace it before or after risk | Document owner, dependency, and validation steps |
| Revoke | Stop the old value from working | Treat confirmed exposure as access loss |
| Expire | Limit how long it remains valid | Prefer short-lived credentials where practical |

Two questions guide every review:

1. Who can see this secret?
2. What can they do if they have it?

If the answer is vague, the system needs clearer ownership and permissions.

## 💻 Code Example

```python
from __future__ import annotations

from dataclasses import dataclass


SECRET_TYPES = {
    "api_key": "service API access",
    "password": "user or service login",
    "private_key": "cryptographic identity",
    "database_url": "database connection",
    "session_token": "temporary authenticated session",
}


@dataclass(frozen=True)
class SecretRecord:
    name: str
    secret_type: str
    owner: str
    storage: str
    rotation_days: int
    visible_to: tuple[str, ...]


def review_secret(record: SecretRecord) -> list[str]:
    issues: list[str] = []
    if record.secret_type not in SECRET_TYPES:
        issues.append("unsupported secret type")
    if not record.owner.strip():
        issues.append("missing owner")
    if record.storage.lower() in {"source code", "plain text file", "shared document"}:
        issues.append("unsafe storage location")
    if record.rotation_days <= 0 or record.rotation_days > 180:
        issues.append("rotation window needs review")
    if len(record.visible_to) > 3:
        issues.append("visibility may be broader than least privilege")
    return issues or ["inventory record looks reviewable"]


def main() -> None:
    record = SecretRecord(
        name="billing-api-token",
        secret_type="api_key",
        owner="payments-team",
        storage="secret manager",
        rotation_days=90,
        visible_to=("deploy-bot", "payments-oncall"),
    )
    print(review_secret(record))


if __name__ == "__main__":
    main()
```

This code reviews metadata, not real secret values. That is intentional. A good inventory can describe the purpose, owner, storage location, and rotation plan without exposing the credential itself.

## ⚠️ Common Mistakes

- Treating an environment variable as automatically safe even though it can still be logged, dumped, inherited, or misconfigured.
- Keeping one shared long-lived token because rotation feels inconvenient.
- Recording raw secrets in issue trackers, screenshots, test fixtures, or support bundles.
- Giving every developer or automation job broad access "just in case."
- Confusing secret detection with permission to inspect systems you do not own.

## 💡 Reminder

You do not need to know a secret's value to improve how it is owned, stored, rotated, and reviewed.

## 🧼 Clean-Code Lens

- Keep secret metadata separate from secret values.
- Store owner, purpose, storage location, rotation interval, and dependency notes.
- Make review functions return structured findings instead of printing directly.
- Use neutral language such as "needs review" instead of accusing a person or team.
- Keep beginner exercises local and fictional.

## 🧪 Practice Tasks

1. Write three fictional `SecretRecord` examples for an API key, a database URL, and a private key.
2. Add a `last_rotated_days_ago` field and flag records where the value is greater than `rotation_days`.
3. Create a table that lists who can view each fictional secret and why they need that access.
4. Rewrite one unsafe storage example into a safer storage plan.
5. Explain why a report should contain a secret name and owner, but not the raw secret value.

## ✅ Knowledge Check

1. Why is a secret best understood as "permission in text form"?
2. What is the difference between rotation and revocation?
3. Why is a source-code repository a poor place for a live API key?
4. What metadata can a team record without exposing the secret value?
5. Why should beginner exercises use fictional local fixtures?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: bearer access, service permission, blast radius
END

QUESTION 2
BEGIN
  CONSIDER: planned replacement, emergency invalidation, old value stops working
END

QUESTION 3
BEGIN
  CONSIDER: history, forks, screenshots, broad read access, accidental logging
END

QUESTION 4
BEGIN
  CONSIDER: owner, purpose, storage, rotation, dependencies, access group
END

QUESTION 5
BEGIN
  CONSIDER: consent, safety, repeatability, no real credential exposure
END
```

## 🔗 Resources

- [Python 3.14 `secrets`](https://docs.python.org/3.14/library/secrets.html)
- [Python 3.14 `os`](https://docs.python.org/3.14/library/os.html)
- [OWASP Secrets Management Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html)
- [OWASP Least Privilege Principle](https://owasp.org/www-community/controls/Least_Privilege_Principle)

## 🧭 Takeaways

- Secrets deserve lifecycle thinking, not one-time hiding.
- Secret metadata can be reviewed without exposing raw values.
- Least privilege means every person, process, and file gets only the access it needs.
- Defensive training must stay authorized, local, and leak-free.
