from dataclasses import dataclass
from pathlib import Path


BLOCKED_MARKERS = ("password", "secret", "api key", "real customer", "home address")
OUTPUT_DIR = Path("generated/month08-interview-evidence")


@dataclass(frozen=True)
class EvidenceCard:
    question: str
    plain_answer: str
    example: str
    boundary: str


def combined_text(card: EvidenceCard) -> str:
    return " ".join(
        [card.question, card.plain_answer, card.example, card.boundary]
    ).lower()


def validate_card(card: EvidenceCard) -> list[str]:
    blockers: list[str] = []
    if len(card.plain_answer.split()) < 12:
        blockers.append("plain answer needs more explanation")
    if len(card.example.split()) < 10:
        blockers.append("example needs a concrete practice scenario")
    if "does not prove" not in card.boundary.lower():
        blockers.append("boundary should say what the card does not prove")
    text = combined_text(card)
    for marker in BLOCKED_MARKERS:
        if marker in text:
            blockers.append(f"unsafe marker found: {marker}")
    return blockers


def write_card(card: EvidenceCard) -> Path:
    blockers = validate_card(card)
    if blockers:
        raise ValueError("; ".join(blockers))
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    path = OUTPUT_DIR / "evidence-card.md"
    path.write_text(
        f"# {card.question}\n\n{card.plain_answer}\n\nExample: {card.example}\n\nBoundary: {card.boundary}\n",
        encoding="utf-8",
    )
    return path


card = EvidenceCard(
    question="How do you make Python code easier to review?",
    plain_answer="I keep functions small, name values clearly, and separate calculation from file output.",
    example="In a fictional learning-log project, validation returned messages before the script wrote a report.",
    boundary="This answer does not prove job readiness or approval; it shows a practice habit.",
)

print(write_card(card))