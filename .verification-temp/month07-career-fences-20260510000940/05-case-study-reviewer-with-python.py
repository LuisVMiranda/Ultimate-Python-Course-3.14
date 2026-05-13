from dataclasses import dataclass
from pathlib import Path
import json


BLOCKED_MARKERS = ("password", "api key", "secret", "real customer", "home address")
INFLATED_MARKERS = ("guaranteed", "perfect", "production ready", "job ready")


@dataclass(frozen=True)
class CaseStudyDraft:
    title: str
    audience: str
    problem: str
    decisions: tuple[str, ...]
    evidence: tuple[str, ...]
    limitations: tuple[str, ...]
    next_steps: tuple[str, ...]
    boundary: str


def all_text(draft: CaseStudyDraft) -> str:
    values = [
        draft.title,
        draft.audience,
        draft.problem,
        draft.boundary,
        *draft.decisions,
        *draft.evidence,
        *draft.limitations,
        *draft.next_steps,
    ]
    return " ".join(values).lower()


def review_case_study(draft: CaseStudyDraft) -> dict[str, list[str] | bool]:
    blockers: list[str] = []
    warnings: list[str] = []
    text = all_text(draft)

    if len(draft.audience.split()) < 5:
        blockers.append("audience is too vague")
    if len(draft.problem.split()) < 10:
        blockers.append("problem needs clearer context")
    if len(draft.decisions) < 2:
        warnings.append("include at least two decisions or tradeoffs")
    if len(draft.evidence) < 3:
        blockers.append("include at least three evidence items")
    if len(draft.limitations) < 2:
        blockers.append("include at least two limitations")
    if len(draft.next_steps) < 2:
        warnings.append("include at least two next steps")
    if "does not prove" not in draft.boundary.lower():
        blockers.append("boundary should say what the story does not prove")

    for marker in BLOCKED_MARKERS:
        if marker in text:
            blockers.append(f"private or unsafe marker found: {marker}")
    for marker in INFLATED_MARKERS:
        if marker in text:
            blockers.append(f"inflated claim marker found: {marker}")

    return {
        "ready_for_feedback": not blockers,
        "blockers": blockers,
        "warnings": warnings,
    }


def write_report(report: dict[str, list[str] | bool], output_dir: Path) -> Path:
    if output_dir.is_absolute() or output_dir.parts[:1] != ("generated",):
        raise ValueError("Output must stay inside generated/.")
    output_dir.mkdir(parents=True, exist_ok=True)
    report_path = output_dir / "case-study-review.json"
    report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    return report_path


draft = CaseStudyDraft(
    title="Learning Log Validator Case Study",
    audience="A mentor reviewing beginner Python portfolio evidence",
    problem="Learning entries were inconsistent, hard to review, and unsafe to publish without checks.",
    decisions=("Use local JSON for inspectable storage", "Separate blockers from warnings in the report"),
    evidence=("unittest clean case", "unittest unsafe marker case", "sample JSON report"),
    limitations=("Local files only", "No account login or synchronization"),
    next_steps=("Add CSV export", "Add README examples for mentor review"),
    boundary="This case study does not prove job readiness, security approval, or production readiness.",
)

report = review_case_study(draft)
path = write_report(report, Path("generated/month07-case-study-review"))
print(path)
print(report["ready_for_feedback"])