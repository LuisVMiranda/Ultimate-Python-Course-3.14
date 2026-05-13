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