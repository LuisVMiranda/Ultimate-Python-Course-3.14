from dataclasses import dataclass


@dataclass(frozen=True)
class ChecklistItem:
    category: str
    question: str
    required_evidence: str
    blocks_publication: bool


def missing_evidence(items: tuple[ChecklistItem, ...], evidence_by_category: dict[str, str]) -> list[str]:
    findings: list[str] = []
    for item in items:
        evidence = evidence_by_category.get(item.category, "").strip()
        if not evidence:
            findings.append(f"{item.category}: missing evidence for {item.question}")
    return findings


items = (
    ChecklistItem("tests", "Do important validation paths have checks?", "test output", True),
    ChecklistItem("privacy", "Does sample data avoid real personal details?", "fictional data note", True),
    ChecklistItem("docs", "Can another beginner run the project?", "README usage section", False),
)

evidence = {"tests": "Five validation tests pass.", "docs": "README has setup and usage."}
print(missing_evidence(items, evidence))
