from dataclasses import dataclass


@dataclass(frozen=True)
class DecisionRecord:
    choice: str
    reason: str
    tradeoff: str
    alternative: str
    revisit_when: str


def review_decision(decision: DecisionRecord) -> list[str]:
    findings: list[str] = []
    if len(decision.choice.split()) < 3:
        findings.append("choice needs a clear action")
    if len(decision.reason.split()) < 6:
        findings.append("reason needs project context")
    if len(decision.tradeoff.split()) < 6:
        findings.append("tradeoff needs a real cost")
    if len(decision.alternative.split()) < 3:
        findings.append("alternative needs another viable option")
    if len(decision.revisit_when.split()) < 5:
        findings.append("revisit condition needs a trigger")
    return findings


def render_decisions(decisions: tuple[DecisionRecord, ...]) -> str:
    lines = ["## Decisions and Tradeoffs", ""]
    for index, decision in enumerate(decisions, start=1):
        lines.extend(
            [
                f"### Decision {index}: {decision.choice}",
                f"- Reason: {decision.reason}",
                f"- Tradeoff: {decision.tradeoff}",
                f"- Alternative considered: {decision.alternative}",
                f"- Revisit when: {decision.revisit_when}",
                "",
            ]
        )
    return "\n".join(lines).strip()


decisions = (
    DecisionRecord(
        choice="Use local JSON storage",
        reason="The learner can inspect the saved records without installing a database.",
        tradeoff="The design is not suitable for simultaneous multi-user writes.",
        alternative="Use SQLite with a small repository layer.",
        revisit_when="The project needs search, transactions, or many saved records.",
    ),
)

print(review_decision(decisions[0]))
print(render_decisions(decisions))