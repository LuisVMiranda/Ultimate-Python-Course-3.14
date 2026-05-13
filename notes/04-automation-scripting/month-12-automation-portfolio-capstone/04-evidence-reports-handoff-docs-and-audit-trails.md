# Evidence Reports, Handoff Docs, And Audit Trails

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Write a structured JSON evidence report for an automation run.
- Keep private filesystem details out of shared reports.
- Create a short operator handoff note.
- Include schema versions so reports can evolve.
- Explain the difference between useful evidence and noisy logs.

## 🧠 Layman Explanation

Evidence is the receipt for your automation. It should tell a teammate what was planned, what changed, who ran it, and where to review the result. It should not dump every private detail from the computer.

> Key mental model: good evidence helps a reviewer trust the run without exposing more information than they need.

## 🌍 Why This Matters

In real teams, scripts often run during support, operations, reporting, QA, or release work. When something goes wrong, people ask: "Who ran it?", "What did it touch?", "What changed?", and "Can we compare this with the next run?" Structured evidence answers those questions better than scattered terminal output.

The Cybersecurity Agent reviews privacy and redaction, the Testing and Quality Agent reviews report contracts, and the Proofreading and Learning Experience Agent makes sure the handoff note is clear for future operators.

## 📚 Concept Walkthrough

| Evidence Item | Why It Exists | Privacy Rule |
|---|---|---|
| schema version | supports future changes | never omit it |
| operator | human accountability | display name only |
| mode | dry-run or apply context | exact value |
| action counts | quick review | counts before details |
| display paths | reviewable file names | relative paths, not full private paths |
| handoff note | human operating context | short, plain English |

## 💻 Code Example

```python
from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path


@dataclass(frozen=True)
class EvidenceAction:
    display_path: str
    action: str
    result: str


@dataclass(frozen=True)
class RunEvidence:
    schema_version: int
    operator: str
    mode: str
    generated_at: str
    planned_count: int
    changed_count: int
    actions: tuple[EvidenceAction, ...]


def display_path(workspace: Path, file_path: Path) -> str:
    return file_path.resolve().relative_to(workspace.resolve()).as_posix()


def write_evidence(evidence: RunEvidence, output_path: Path) -> Path:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(
        json.dumps(asdict(evidence), indent=2, sort_keys=True),
        encoding="utf-8",
        newline="\n",
    )
    return output_path


def write_handoff_note(evidence: RunEvidence, output_path: Path) -> Path:
    lines = [
        "# Workflow Toolkit Handoff",
        "",
        f"- Operator: {evidence.operator}",
        f"- Mode: {evidence.mode}",
        f"- Planned actions: {evidence.planned_count}",
        f"- Changed files: {evidence.changed_count}",
        f"- Generated at: {evidence.generated_at}",
        "",
        "Review the JSON evidence before running apply mode again.",
    ]
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    return output_path


def main() -> None:
    workspace = Path(".verification-temp") / "month12-evidence"
    report = workspace / "reports" / "daily.generated"
    report.parent.mkdir(parents=True, exist_ok=True)
    report.write_text("synthetic generated report\n", encoding="utf-8", newline="\n")

    action = EvidenceAction(
        display_path=display_path(workspace, report),
        action="delete",
        result="planned",
    )
    evidence = RunEvidence(
        schema_version=1,
        operator="Course Learner",
        mode="dry-run",
        generated_at=datetime(2026, 5, 4, 12, 0, tzinfo=timezone.utc).isoformat(),
        planned_count=1,
        changed_count=0,
        actions=(action,),
    )
    output = workspace / "toolkit-output"
    write_evidence(evidence, output / "run-evidence.json")
    write_handoff_note(evidence, output / "HANDOFF.md")
    print("wrote evidence and handoff")


if __name__ == "__main__":
    main()
```

The report stores `reports/daily.generated` instead of a full absolute path. That makes the evidence useful for review while reducing private path exposure.

## ⚠️ Common Mistakes

- Treating terminal output as the only audit trail.
- Writing absolute user folders into shared portfolio artifacts.
- Forgetting a report schema version.
- Mixing successful changes and planned changes without clear result fields.
- Writing a long handoff note that hides the operator's next step.

## 💡 Reminder

Evidence should answer the reviewer's first questions quickly: who ran it, what mode, what was planned, what changed, and where to inspect details.

## 🧼 Clean-Code Lens

- Keep evidence models small and serializable.
- Use relative display paths for shared reports.
- Keep JSON evidence machine-readable.
- Keep handoff notes human-readable.
- Store generated timestamps in an explicit timezone.

## 🧪 Practice Tasks

1. Add a `tool_version` field to `RunEvidence`.
2. Add a `warning` field for partial scans.
3. Add a test that rejects display paths outside the workspace.
4. Add a short "rollback notes" section to the handoff note.
5. Compare JSON evidence with a plain text log and explain where each belongs.

## ✅ Knowledge Check

1. Why should evidence use relative display paths?
2. What does `schema_version` make easier later?
3. Why are planned and changed counts both useful?
4. What should a handoff note explain that JSON does not?
5. Why should timestamps include timezone information?

## 🔑 Answer-Key Pointers

```text
TASKS
BEGIN
  CONSIDER: schema, operator, mode, counts, relative display path
  WATCH: absolute private paths, noisy logs, missing timezone, unclear result
  REVIEW: JSON for machines, handoff Markdown for humans
END
```

## 🔗 Resources

- [Official Python 3.14 `json` documentation](https://docs.python.org/3.14/library/json.html)
- [Official Python 3.14 `datetime` documentation](https://docs.python.org/3.14/library/datetime.html)
- [Official Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)

## 🧭 Takeaways

- Evidence is a review artifact, not a data dump.
- JSON reports and Markdown handoff notes serve different audiences.
- Privacy-aware display paths make portfolio evidence safer to share.
