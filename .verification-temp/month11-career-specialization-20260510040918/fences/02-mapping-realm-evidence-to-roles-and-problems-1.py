from dataclasses import dataclass


@dataclass(frozen=True)
class EvidenceItem:
    realm: str
    problem: str
    project: str
    proof: str
    boundary: str


def render_evidence_table(items: list[EvidenceItem]) -> str:
    lines = [
        "| Realm | Problem | Project | Proof | Boundary |",
        "|---|---|---|---|---|",
    ]
    for item in items:
        lines.append(f"| {item.realm} | {item.problem} | {item.project} | {item.proof} | {item.boundary} |")
    return "\n".join(lines)


evidence = [
    EvidenceItem(
        realm="Testing and Quality",
        problem="A small utility needs confidence before refactoring.",
        project="Fictional invoice parser with regression tests.",
        proof="README section plus passing local unittest output.",
        boundary="Does not prove coverage of every accounting rule.",
    ),
    EvidenceItem(
        realm="Automation",
        problem="Reports are renamed manually and inconsistently.",
        project="Dry-run file organizer for fictional report names.",
        proof="Sample plan output and safety checklist.",
        boundary="Does not touch real company folders.",
    ),
]

print(render_evidence_table(evidence))