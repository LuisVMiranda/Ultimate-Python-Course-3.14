# 05 - Writing Threat Model Documents and Review Evidence

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Describe the sections of a useful threat model document.
- Separate assumptions, evidence, findings, and decisions.
- Redact sensitive details before sharing a review artifact.
- Write Markdown and JSON outputs for different readers.
- Use Python to render a small threat-model handoff document.

## 🧠 Layman Explanation

A threat model document is the receipt for the security conversation. It records what the team reviewed, what it believes, what could go wrong, what controls exist, and what work remains.

The document should help future maintainers. It should not expose secrets, private architecture, or unverified accusations.

> Mental model: a threat model document should be useful enough to act on and careful enough to share with the right audience.

## 🌍 Why This Matters

Threat modeling creates value only when the results survive the meeting. Engineers need tickets, tests, design notes, and review evidence. Security reviewers need enough structure to challenge assumptions. Product owners need risk language that is understandable and not sensational.

Python can help by producing stable JSON for automation and Markdown for human review.

## 📚 Concept Walkthrough

| Section | Purpose | Good Evidence |
|---|---|---|
| Scope | What was reviewed | App name, owner, version, included features |
| Assumptions | Beliefs to revisit | "Admin route requires staff role" |
| Assets and actors | What matters and who interacts | Classified asset list, role list |
| Data flows | How data moves | Entry points, trust boundaries, controls |
| Findings | What needs review | Scenario, rating, confidence, next step |
| Decisions | What the team chose | Accepted risk, planned fix, owner |
| Open questions | What is not known yet | Missing evidence or design owner |

A good document keeps facts and opinions separate. "The route has an ownership test" is evidence. "This looks risky" is a finding that needs support.

## 💻 Code Example

```python
from __future__ import annotations

import json
import re
from dataclasses import asdict, dataclass
from pathlib import Path


@dataclass(frozen=True)
class ReviewDecision:
    decision_id: str
    summary: str
    owner: str
    evidence: str


SECRET_PATTERNS = [
    re.compile(r"(?i)(token|secret|password|api_key)=\S+"),
    re.compile(r"(?i)bearer\s+[a-z0-9._-]+"),
]


def redact(text: str) -> str:
    redacted = text
    for pattern in SECRET_PATTERNS:
        redacted = pattern.sub("[REDACTED]", redacted)
    return redacted[:800] + ("...[TRUNCATED]" if len(redacted) > 800 else "")


def render_decision_report(app_name: str, decisions: list[ReviewDecision]) -> str:
    if not app_name.strip():
        raise ValueError("app name is required")
    lines = [f"# Threat Model Decisions: {app_name}", "", "## Decisions", ""]
    for decision in decisions:
        if not decision.owner.strip():
            raise ValueError(f"{decision.decision_id} is missing an owner")
        lines.append(f"- `{decision.decision_id}` **{redact(decision.summary)}**")
        lines.append(f"  - Owner: {decision.owner}")
        lines.append(f"  - Evidence: {redact(decision.evidence)}")
    return "\n".join(lines) + "\n"


def write_decision_files(app_name: str, decisions: list[ReviewDecision], output_dir: Path) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    payload = {
        "app_name": redact(app_name),
        "decisions": [
            {
                "decision_id": item.decision_id,
                "summary": redact(item.summary),
                "owner": item.owner,
                "evidence": redact(item.evidence),
            }
            for item in decisions
        ],
    }
    (output_dir / "threat-model-decisions.json").write_text(json.dumps(payload, indent=2, sort_keys=True), encoding="utf-8")
    (output_dir / "threat-model-decisions.md").write_text(render_decision_report(app_name, decisions), encoding="utf-8")


if __name__ == "__main__":
    sample = [
        ReviewDecision(
            "D1",
            "Use generic reset-token errors for public responses.",
            "web team",
            "Reviewed login design. Example secret=abc123 must not appear in reports.",
        )
    ]
    print(render_decision_report("Training Notes App", sample))
```

This renderer shows a common portfolio pattern: structured evidence in JSON, readable handoff in Markdown, and redaction before sharing.

## ⚠️ Common Mistakes

- Mixing assumptions and confirmed evidence.
- Sharing diagrams that reveal private infrastructure without approval.
- Leaving decisions ownerless.
- Writing findings without next steps.
- Reporting raw tokens, credentials, private URLs, or user records.
- Letting the document become stale after design changes.

## 💡 Reminder

The document is part of the security control. If it is vague, stale, or unsafe to share, it cannot guide reliable work.

## 🧼 Clean-Code Lens

- Keep report rendering separate from model validation.
- Redact before writing Markdown.
- Keep JSON machine-readable and Markdown human-readable.
- Validate required owners and app names.
- Make outputs deterministic so diffs are meaningful.

## 🧪 Practice Tasks

1. Add an `open_questions` section to the Markdown report.
2. Add an `updated_at` field to the JSON payload.
3. Add a redaction pattern for private package URLs.
4. Write a test for missing decision owner.
5. Add a "review cadence" note for when the model should be revisited.

## ✅ Knowledge Check

1. Why should assumptions and evidence be separate?
2. Why are JSON and Markdown both useful?
3. What types of details should be redacted?
4. Why does every decision need an owner?
5. How can a stale threat model create risk?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  CONSIDER: belief versus proof, future challenge, review clarity
END

CHECK 2
BEGIN
  CONSIDER: automation, human handoff, stable reports
END

CHECK 3
BEGIN
  CONSIDER: tokens, secrets, private URLs, user records, infrastructure
END

CHECK 4
BEGIN
  CONSIDER: accountability, follow-up, mitigation, maintenance
END

CHECK 5
BEGIN
  CONSIDER: changed design, false confidence, outdated controls
END
```

## 🔗 Resources

- [Python 3.14 `json`](https://docs.python.org/3.14/library/json.html)
- [Python 3.14 `pathlib`](https://docs.python.org/3.14/library/pathlib.html)
- [Python 3.14 `re`](https://docs.python.org/3.14/library/re.html)
- [OWASP Threat Modeling Process](https://owasp.org/www-community/Threat_Modeling_Process)
- [OWASP Threat Modeling Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Threat_Modeling_Cheat_Sheet.html)

## 🧭 Takeaways

- Threat model documents preserve security decisions beyond a meeting.
- Evidence, assumptions, findings, and decisions should remain separate.
- Redaction and ownership are part of professional security communication.
