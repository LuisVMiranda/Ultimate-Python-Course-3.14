from dataclasses import dataclass


@dataclass(frozen=True)
class DataFlowNote:
    source: str
    expected_fields: tuple[str, ...]
    transformation: str
    destination: str
    evidence: str


def review_data_flow(note: DataFlowNote) -> list[str]:
    issues: list[str] = []
    combined = " ".join(
        [
            note.source,
            " ".join(note.expected_fields),
            note.transformation,
            note.destination,
            note.evidence,
        ]
    ).lower()

    if "local" not in combined:
        issues.append("Explain the local data boundary.")
    if len(note.expected_fields) < 3:
        issues.append("Name at least three expected fields.")
    if "status" not in note.evidence.lower() and "issue" not in note.evidence.lower():
        issues.append("Name review evidence such as status or issues.")
    if "secret" in combined or "token" in combined:
        issues.append("Remove secret-like details.")
    return issues


note = DataFlowNote(
    source="Local fictional architecture note data.",
    expected_fields=("purpose", "components", "data_flow", "safety_boundary"),
    transformation="Validation checks completeness and public-sharing safety.",
    destination="Local Markdown notes and JSON review report.",
    evidence="Each note receives a status and issue list.",
)

print(review_data_flow(note))