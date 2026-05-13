from dataclasses import dataclass


@dataclass(frozen=True)
class ReviewNote:
    area: str
    evidence: str
    action: str
    blocks_publication: bool


def summarize_notes(notes: tuple[ReviewNote, ...]) -> dict[str, int]:
    blockers = sum(1 for note in notes if note.blocks_publication)
    ready_notes = len(notes) - blockers
    return {"total": len(notes), "blockers": blockers, "ready_notes": ready_notes}


notes = (
    ReviewNote(
        area="tests",
        evidence="Validation tests pass for missing topic and negative minutes.",
        action="Keep tests in the README evidence section.",
        blocks_publication=False,
    ),
    ReviewNote(
        area="privacy",
        evidence="Example data still contains a real email address.",
        action="Replace with fictional sample data before publishing.",
        blocks_publication=True,
    ),
)

print(summarize_notes(notes))
