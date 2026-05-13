from dataclasses import dataclass


@dataclass(frozen=True)
class TradeoffNote:
    decision: str
    benefit: str
    cost: str
    evidence: str
    limit: str


def review_tradeoff(note: TradeoffNote) -> list[str]:
    issues: list[str] = []
    values = (note.decision, note.benefit, note.cost, note.evidence, note.limit)
    combined = " ".join(values).lower()

    for label, value in {
        "decision": note.decision,
        "benefit": note.benefit,
        "cost": note.cost,
        "evidence": note.evidence,
        "limit": note.limit,
    }.items():
        if len(value.split()) < 4:
            issues.append(f"Explain the {label} more clearly.")

    if "scales to millions" in combined or "fully secure" in combined:
        issues.append("Replace unsupported absolute claims.")
    if "measure" not in combined and "test" not in combined and "report" not in combined:
        issues.append("Connect the tradeoff to evidence.")
    return issues


tradeoff = TradeoffNote(
    decision="Write local Markdown and JSON reports instead of publishing automatically.",
    benefit="The learner can review output before sharing it publicly.",
    cost="The workflow requires a manual publishing step later.",
    evidence="The generator reports note status and validation issues.",
    limit="This does not prove deployment readiness or public hosting safety.",
)

print(review_tradeoff(tradeoff))