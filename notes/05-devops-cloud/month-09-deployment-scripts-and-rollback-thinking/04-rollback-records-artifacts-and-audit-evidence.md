# Rollback Records, Artifacts, And Audit Evidence

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain what release evidence should contain.
- Create a rollback record that points to a known previous version.
- Write JSON evidence without exposing private deployment details.
- Use hashes to identify evidence content without storing extra secrets.

## 🧠 Layman Explanation

Release evidence is the receipt for a deployment. If something goes wrong later, the team should not have to guess what was released, who approved it, what checks ran, and how to roll back.

> Key mental model: rollback records should be boring enough to follow during stress.

The best rollback note is not a dramatic incident document. It is a clear set of fields and steps that someone can read quickly while users are affected.

## 🌍 Why This Matters

Deployments often become audit questions: What version changed? Did checks pass? Was production approval present? What rollback option existed? If evidence is scattered across shell history, chat, CI logs, and local notebooks, the team loses time.

Python can write consistent JSON and Markdown artifacts. The security challenge is to include enough useful information without leaking tokens, customer data, private hostnames, or internal paths.

## 📚 Concept Walkthrough

| Evidence Field | Good Content | Avoid |
|---|---|---|
| `service` | Public service slug | Secret project code names |
| `version` | Immutable release version | Moving labels like `latest` |
| `environment` | `staging` or `production` | Full private hostnames |
| `status` | `planned`, `ready`, `blocked`, `rolled_back` | Vague words like `done` |
| `checks` | Redacted check names and status | Raw URLs with tokens |
| `rollback_version` | Previous known version | Unverified guess |
| `evidence_hash` | Digest of the evidence payload | Raw secret values |

Hashes are useful for identity, not secrecy. A digest can show that two evidence files match, but it does not make sensitive input safe to publish.

## 💻 Code Example

```python
from __future__ import annotations

import hashlib
import json
from pathlib import Path


def build_evidence(service: str, version: str, rollback_version: str) -> dict[str, object]:
    return {
        "service": service,
        "version": version,
        "environment": "staging",
        "status": "ready",
        "checks": [{"name": "startup", "ok": True}, {"name": "version", "ok": True}],
        "rollback_version": rollback_version,
    }


def write_evidence(evidence: dict[str, object], output_dir: Path) -> Path:
    output_dir.mkdir(parents=True, exist_ok=True)
    payload = json.dumps(evidence, indent=2, sort_keys=True)
    digest = hashlib.sha256(payload.encode("utf-8")).hexdigest()[:16]
    final_payload = dict(evidence)
    final_payload["evidence_hash"] = digest

    path = output_dir / "release-evidence.json"
    path.write_text(json.dumps(final_payload, indent=2, sort_keys=True), encoding="utf-8")
    return path


target = Path(".verification-temp") / "month09-lesson04-evidence"
evidence_path = write_evidence(build_evidence("orders-api", "2026.05.04", "2026.04.28"), target)
print(evidence_path.as_posix())
```

This example writes only local evidence. It does not call a deployment platform or reveal a real endpoint.

## ⚠️ Common Mistakes

- Recording only success and losing information about blocked releases.
- Writing raw environment variables into release evidence.
- Storing rollback instructions without the previous version.
- Hashing secret data and assuming that makes it safe to share.
- Letting evidence paths escape the workspace.

## 💡 Reminder

Evidence is for teammates under pressure. Prefer clear fields over clever formatting.

## 🧼 Clean-Code Lens

- Keep evidence JSON stable with sorted keys.
- Write into a dedicated output folder.
- Use relative, reviewable artifact names.
- Redact before writing, not after.
- Keep rollback instructions tied to a specific version.

## 🧪 Practice Tasks

1. Add a Markdown rollback note that lists service, current version, rollback version, and operator checklist.
2. Add a rule that refuses to write evidence if `rollback_version` is empty for production.
3. Add a `created_at` field and decide whether tests should freeze it.
4. Explain why evidence hashes help audits but do not protect secrets.

## ✅ Knowledge Check

1. What question does release evidence answer after deployment?
2. Why should rollback instructions include a specific previous version?
3. Why is a hash not a safe way to publish secret input?
4. What fields should be redacted before evidence is written?
5. Why should evidence paths stay inside a known output folder?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: service, version, status, checks, rollback version
  CONSIDER: digest identity, not secrecy
  WATCH: raw env vars, tokens, hostnames, private paths
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: json](https://docs.python.org/3.14/library/json.html)
- [Official Python 3.14 documentation: hashlib](https://docs.python.org/3.14/library/hashlib.html)
- [Official Python 3.14 documentation: pathlib](https://docs.python.org/3.14/library/pathlib.html)

## 🧭 Takeaways

- Release evidence should explain what changed and what checks ran.
- Rollback records should be clear before the release starts.
- Redaction must happen before evidence touches disk.

