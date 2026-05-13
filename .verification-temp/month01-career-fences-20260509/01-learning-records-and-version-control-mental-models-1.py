from dataclasses import dataclass


@dataclass(frozen=True)
class LearningEntry:
    date: str
    topic: str
    evidence: str
    next_action: str


def summarize_entry(entry: LearningEntry) -> str:
    return (
        f"{entry.date}: studied {entry.topic}. "
        f"Evidence: {entry.evidence}. "
        f"Next: {entry.next_action}."
    )


entry = LearningEntry(
    date="2026-05-09",
    topic="Git snapshots",
    evidence="Created a local repository and made one small commit",
    next_action="Practice reading git status before committing",
)

print(summarize_entry(entry))