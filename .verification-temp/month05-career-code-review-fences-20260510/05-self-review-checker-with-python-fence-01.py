from dataclasses import dataclass
from pathlib import Path
import json


BLOCKED_TERMS = ("password", "secret", "token", ".env", "home address")
SAFE_OUTPUT_PREFIX = "generated/"


@dataclass(frozen=True)
class ChangedFile:
    path: str
    summary: str
    tests: tuple[str, ...]
    docs_note: str
    output_path: str = ""


def contains_private_marker(text: str) -> str:
    lowered = text.lower()
    for term in BLOCKED_TERMS:
        if term in lowered:
            return term
    return ""


def review_change(change: ChangedFile) -> list[str]:
    findings: list[str] = []
    combined_text = " ".join((change.path, change.summary, change.docs_note, change.output_path))
    marker = contains_private_marker(combined_text)
    if marker:
        findings.append(f"blocked private marker: {marker}")
    if len(change.summary.split()) < 5:
        findings.append("summary is too vague")
    if change.path.endswith(".py") and not change.tests:
        findings.append("Python change needs test evidence or a clear reason")
    if change.path.lower().endswith(("readme.md", ".md")) and not change.docs_note.strip():
        findings.append("documentation change needs a docs note")
    if change.output_path and not change.output_path.startswith(SAFE_OUTPUT_PREFIX):
        findings.append("generated output should stay under generated/")
    return findings


def review_changes(changes: tuple[ChangedFile, ...]) -> dict[str, object]:
    findings = {change.path: review_change(change) for change in changes}
    blockers = {path: notes for path, notes in findings.items() if notes}
    return {"ready_for_human_review": not blockers, "findings": blockers}


def write_report(path: Path, report: dict[str, object]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(report, indent=2), encoding="utf-8")


changes = (
    ChangedFile(
        path="learning_log.py",
        summary="Rejects empty topics before writing a local report.",
        tests=("test_empty_topic_is_rejected",),
        docs_note="README mentions validation behavior.",
        output_path="generated/month05-review/report.json",
    ),
)

report = review_changes(changes)
write_report(Path("generated/month05-review/self-review.json"), report)
print(report["ready_for_human_review"])
