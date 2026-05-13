from dataclasses import dataclass
from pathlib import Path
import json


VALID_CATEGORIES = {"concept", "code-reading", "behavioral"}
BLOCKED_MARKERS = ("password", "secret", "api key", "real customer", "private repo")
INFLATED_MARKERS = ("guaranteed", "perfect", "job ready", "production ready")


@dataclass(frozen=True)
class QACard:
    category: str
    question: str
    answer: str
    evidence: str
    boundary: str


def review_card(card: QACard) -> list[str]:
    blockers: list[str] = []
    text = " ".join([card.category, card.question, card.answer, card.evidence, card.boundary]).lower()
    if card.category not in VALID_CATEGORIES:
        blockers.append("invalid category")
    if len(card.answer.split()) < 12:
        blockers.append("answer needs more explanation")
    if len(card.evidence.split()) < 8:
        blockers.append("evidence needs a concrete practice example")
    if "does not prove" not in card.boundary.lower():
        blockers.append("boundary should state what the card does not prove")
    for marker in BLOCKED_MARKERS:
        if marker in text:
            blockers.append(f"blocked private marker found: {marker}")
    for marker in INFLATED_MARKERS:
        if marker in text:
            blockers.append(f"inflated claim marker found: {marker}")
    return blockers


def render_deck(cards: tuple[QACard, ...]) -> str:
    lines = ["# Python Interview Q&A Deck", ""]
    for index, card in enumerate(cards, start=1):
        lines.extend(
            [
                f"## {index}. {card.question}",
                "",
                f"- Category: {card.category}",
                f"- Answer: {card.answer}",
                f"- Evidence: {card.evidence}",
                f"- Boundary: {card.boundary}",
                "",
            ]
        )
    return "\n".join(lines)


def write_deck(cards: tuple[QACard, ...], output_dir: Path) -> None:
    if output_dir.is_absolute() or output_dir.parts[:1] != ("generated",):
        raise ValueError("Output must stay under generated/.")
    output_dir.mkdir(parents=True, exist_ok=True)
    findings = {card.question: review_card(card) for card in cards}
    (output_dir / "qa-deck.md").write_text(render_deck(cards), encoding="utf-8")
    (output_dir / "qa-deck-report.json").write_text(json.dumps(findings, indent=2), encoding="utf-8")


cards = (
    QACard(
        category="concept",
        question="What is a function?",
        answer="A function is a named reusable action that can receive inputs and return a result.",
        evidence="In a fictional report script, validation lived in one function and rendering lived in another.",
        boundary="This answer does not prove advanced design skill; it explains beginner function use.",
    ),
)

write_deck(cards, Path("generated/month08-qa-deck-builder"))
print("deck written")