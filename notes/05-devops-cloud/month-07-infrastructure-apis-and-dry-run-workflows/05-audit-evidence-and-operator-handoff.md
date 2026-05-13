# 05 - Audit Evidence And Operator Handoff

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain audit evidence in everyday language.
- Write JSON and text handoff files for a tag-change run.
- Redact sensitive account-like identifiers in summaries.
- Validate report shape with beginner-friendly tests.

## 🧠 Layman Explanation

Audit evidence is the receipt for an automation run. It tells another person what was requested, what was planned, what was applied, and what still needs attention.

An operator handoff is the note you leave for the next teammate. It should not force them to rerun the tool just to understand what happened. It should also avoid leaking secrets, full account IDs, or private resource naming patterns into places where they do not belong.

> Mental model: if the automation matters, the receipt matters too.

## 🌍 Why This Matters

DevOps work often happens during reviews, migrations, incidents, and compliance checks. A script that changes resources but leaves no clear evidence creates risk for the team. A script that writes too much sensitive detail creates a different risk.

| Evidence Item | Useful Because | Safety Rule |
|---|---|---|
| Metadata | Explains scope | Redact account-like values |
| Plan summary | Shows intended change | Count update and no-op items |
| Apply summary | Shows actual outcome | Count failures separately |
| Handoff text | Helps the next operator | Keep it concise and factual |
| JSON payload | Supports automated review | Use stable keys and sorted output |

## 📚 Concept Walkthrough

A useful evidence bundle should answer:

1. Which account alias, region, and service were targeted?
2. Was this dry-run or apply mode?
3. How many resources were planned for update?
4. How many resources were updated, skipped, or failed?
5. What should a teammate inspect next?

Store evidence in a project-local output folder during learning. Avoid system temp folders for course examples because learners should be able to find and inspect the generated files.

## 💻 Code Example

This example writes a small evidence bundle and tests that sensitive identifiers are masked.

```python
from dataclasses import dataclass, asdict
from pathlib import Path
import json
import shutil
import unittest


@dataclass(frozen=True)
class RunMetadata:
    account_alias: str
    account_id: str
    region: str
    service: str
    mode: str


@dataclass(frozen=True)
class RunSummary:
    planned_updates: int
    planned_no_ops: int
    applied_updates: int
    skipped: int
    failed: int


def reset_output(path: Path) -> None:
    if path.exists():
        shutil.rmtree(path)
    path.mkdir(parents=True)


def mask_account_id(account_id: str) -> str:
    if len(account_id) < 4:
        return "***"
    return f"***{account_id[-4:]}"


def build_evidence(metadata: RunMetadata, summary: RunSummary) -> dict[str, object]:
    if metadata.mode not in {"dry-run", "apply"}:
        raise ValueError("mode must be dry-run or apply")
    return {
        "metadata": {
            "account_alias": metadata.account_alias,
            "account_id": mask_account_id(metadata.account_id),
            "region": metadata.region,
            "service": metadata.service,
            "mode": metadata.mode,
        },
        "summary": asdict(summary),
        "next_review": "inspect failed items before rerun" if summary.failed else "review evidence and keep with change ticket",
    }


def write_evidence_bundle(output_dir: Path, metadata: RunMetadata, summary: RunSummary) -> dict[str, object]:
    output_dir.mkdir(parents=True, exist_ok=True)
    payload = build_evidence(metadata, summary)
    (output_dir / "run-evidence.json").write_text(
        json.dumps(payload, indent=2, sort_keys=True),
        encoding="utf-8",
    )
    handoff = (
        f"{metadata.mode} {metadata.service} tag run in {metadata.account_alias}/{metadata.region}\n"
        f"planned_updates={summary.planned_updates}; applied_updates={summary.applied_updates}; failed={summary.failed}\n"
        f"next_review={payload['next_review']}\n"
    )
    (output_dir / "handoff.txt").write_text(handoff, encoding="utf-8")
    return payload


class EvidenceBundleTests(unittest.TestCase):
    def test_writes_redacted_json_and_handoff(self) -> None:
        root = Path(".verification-temp") / "tag-evidence"
        reset_output(root)
        metadata = RunMetadata("dev-platform", "123456789012", "us-east-1", "compute", "dry-run")
        summary = RunSummary(2, 1, 0, 0, 0)
        payload = write_evidence_bundle(root, metadata, summary)
        saved = json.loads((root / "run-evidence.json").read_text(encoding="utf-8"))
        handoff = (root / "handoff.txt").read_text(encoding="utf-8")
        self.assertEqual(saved, payload)
        self.assertEqual(saved["metadata"]["account_id"], "***9012")
        self.assertNotIn("123456789012", handoff)
        self.assertIn("planned_updates=2", handoff)

    def test_invalid_mode_is_rejected(self) -> None:
        metadata = RunMetadata("dev", "1234", "us-east-1", "compute", "force")
        summary = RunSummary(0, 0, 0, 0, 0)
        with self.assertRaises(ValueError):
            build_evidence(metadata, summary)


if __name__ == "__main__":
    unittest.main()
```

## ⚠️ Common Mistakes

- Saving only terminal output instead of structured evidence.
- Writing full account IDs or secret-like values into handoff files.
- Reporting only total resources while hiding failures.
- Making evidence paths unpredictable.
- Forgetting to include what the next operator should inspect.

## 💡 Reminder

Evidence should be useful to teammates without being useful to attackers.

## 🧼 Clean-Code Lens

- Keep JSON payloads stable and sorted.
- Use separate metadata and summary structures.
- Redact before writing files.
- Store learning outputs under a project-local folder.
- Test both saved files and returned payloads.

## 🧪 Practice Tasks

1. Add a `change_ticket` field and validate that it is not empty.
2. Add an evidence field for `batch_size`.
3. Write a handoff warning when `failed > 0`.
4. Explain why JSON and text evidence both help different readers.

## ✅ Knowledge Check

1. What is audit evidence?
2. Why should full account IDs be masked in handoff files?
3. Which function builds the evidence payload before writing files?
4. Why does the example test both JSON and text output?
5. What should the next operator inspect when failures exist?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: receipt, metadata, summary, handoff
  WATCH: redact account_id, do not leak private identifiers
  CONSIDER: build_evidence then write_evidence_bundle
  WATCH: failed items, rerun decision, change ticket
END
```

## 🔗 Resources

- [Official Python 3.14 `json` documentation](https://docs.python.org/3.14/library/json.html)
- [Official Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)
- [Official Python 3.14 `shutil` documentation](https://docs.python.org/3.14/library/shutil.html)
- [Terraform sensitive data guidance](https://developer.hashicorp.com/terraform/language/manage-sensitive-data)

## 🧭 Takeaways

- Infrastructure automation needs reviewable receipts.
- Evidence should be structured, stable, and redacted.
- Operator handoff is part of the tool, not an afterthought.
