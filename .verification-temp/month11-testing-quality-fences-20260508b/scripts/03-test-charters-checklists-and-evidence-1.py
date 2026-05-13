from __future__ import annotations

from dataclasses import dataclass
from datetime import date


PRIVATE_MARKERS = ("token", "password", "secret", "C:\\", "/home/")


@dataclass(frozen=True)
class ExplorationNote:
    charter: str
    observation: str
    risk: str
    should_automate: bool


def redact_observation(observation: str) -> str:
    redacted = observation
    for marker in PRIVATE_MARKERS:
        redacted = redacted.replace(marker, "[redacted]")
    return redacted


def format_evidence(note: ExplorationNote, today: date) -> str:
    automation_hint = "candidate for regression test" if note.should_automate else "manual review note"
    return "\n".join(
        [
            f"Date: {today.isoformat()}",
            f"Charter: {note.charter}",
            f"Observation: {redact_observation(note.observation)}",
            f"Risk: {note.risk}",
            f"Follow-up: {automation_hint}",
        ]
    )


def demo() -> None:
    note = ExplorationNote(
        charter="Explore ticket export privacy",
        observation="Export hid password text but showed customer status.",
        risk="Private notes must not leak into support exports.",
        should_automate=True,
    )
    print(format_evidence(note, date(2026, 5, 8)))


if __name__ == "__main__":
    demo()