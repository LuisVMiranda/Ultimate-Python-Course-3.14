from dataclasses import dataclass


INFLATED_PHRASES = ("perfect", "guaranteed", "production ready", "enterprise grade", "job ready")


@dataclass(frozen=True)
class CaseStudyEnding:
    results: tuple[str, ...]
    evidence: tuple[str, ...]
    limitations: tuple[str, ...]
    next_steps: tuple[str, ...]
    boundary: str


def review_ending(ending: CaseStudyEnding) -> list[str]:
    findings: list[str] = []
    combined = " ".join([*ending.results, *ending.evidence, *ending.limitations, *ending.next_steps, ending.boundary]).lower()

    if len(ending.results) < 2:
        findings.append("include at least two results")
    if len(ending.evidence) < len(ending.results):
        findings.append("each result should have inspectable evidence")
    if len(ending.limitations) < 2:
        findings.append("include at least two limitations")
    if len(ending.next_steps) < 2:
        findings.append("include at least two next steps")
    if "does not prove" not in ending.boundary.lower():
        findings.append("boundary should state what the case study does not prove")

    for phrase in INFLATED_PHRASES:
        if phrase in combined:
            findings.append(f"inflated phrase found: {phrase}")

    return findings


ending = CaseStudyEnding(
    results=(
        "The validator catches missing learning topics before writing a public log.",
        "The report separates blockers from warnings for mentor feedback.",
    ),
    evidence=("unittest output", "sample JSON report"),
    limitations=("Local files only", "No account login or sync"),
    next_steps=("Add CSV export", "Add a dry-run preview for changed entries"),
    boundary="This case study does not prove hiring readiness, security approval, or production readiness.",
)

print(review_ending(ending))