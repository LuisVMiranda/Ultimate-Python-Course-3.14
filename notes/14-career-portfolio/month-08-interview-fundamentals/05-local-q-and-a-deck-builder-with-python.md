# 05 - Local Q&A Deck Builder With Python

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Represent interview Q&A cards with Python data classes.
- Validate answer quality, safety, and boundaries.
- Generate a local Markdown practice deck.
- Save a JSON review report for revision.
- Keep practice artifacts private until reviewed.

## 🧠 Layman Explanation

A Q&A deck is a stack of practice cards. Each card has a question, a short answer, an example, and a reminder about what the answer does not prove.

Python can help build the deck so every card follows the same structure.

> Mental model: make practice repeatable before trying to make it impressive.

## 🌍 Why This Matters

Interview preparation becomes easier when answers are organized. A deck lets learners practice concept questions, code-reading explanations, and behavioral answers without hunting through scattered notes.

This lesson keeps the deck local. It does not call hiring platforms, scrape job posts, publish answers, or store real personal data.

## 📚 Concept Walkthrough

| Deck Part | Responsibility | Professional Habit |
|---|---|---|
| Card category | Groups the question | Keeps study balanced |
| Plain answer | Explains the idea | Prioritizes clarity |
| Evidence | Connects to practice | Avoids empty claims |
| Boundary | States limits | Protects honesty |
| Report | Lists blockers/warnings | Supports revision |

## 💻 Code Example

This builder writes a local Markdown deck and JSON report under `generated/month08-qa-deck-builder/`.

```python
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
```

The deck is deliberately simple. Its value is repeatable structure and reviewable evidence.

## ⚠️ Common Mistakes

- Mixing too many question types without categories.
- Writing answers that sound polished but have no evidence.
- Including secrets, private repository details, or real customer examples.
- Letting generated output write outside `generated/`.
- Treating a practice deck as interview certification.

## 💡 Reminder

A Q&A deck is a practice tool. It should become clearer after review, not louder.

## 🧼 Clean-Code Lens

- Keep card validation separate from rendering.
- Use constants for categories and blocked markers.
- Write Markdown and JSON with UTF-8 encoding.
- Guard output paths before writing files.
- Keep examples fictional and shareable.

## 🧪 Practice Tasks

1. Add a second card for a code-reading question.
2. Add a third card for a behavioral question.
3. Add warnings when the deck has no card in a category.
4. Add a `needs_review` field to each card.
5. Explain why JSON findings are useful beside the Markdown deck.

## ✅ Knowledge Check

1. What categories does this deck support?
2. Why does the builder write both Markdown and JSON?
3. Why should output stay under `generated/`?
4. What makes an evidence field useful?
5. Why is a Q&A deck not certification?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: concept, code-reading, behavioral
END

QUESTION 2
BEGIN
  CONSIDER: human reading, machine-readable findings, revision
END

QUESTION 3
BEGIN
  CONSIDER: predictable local artifacts, cleanup, no private paths
END

QUESTION 4
BEGIN
  CONSIDER: concrete practice, project link, observable habit
END

QUESTION 5
BEGIN
  CONSIDER: practice only, no hiring guarantee, human evaluation
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: pathlib](https://docs.python.org/3.14/library/pathlib.html)
- [Official Python 3.14 documentation: json](https://docs.python.org/3.14/library/json.html)
- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)

## 🧭 Takeaways

- A Q&A deck makes interview practice structured.
- Validation catches missing evidence, unsafe markers, and inflated claims.
- Local Markdown supports human practice; JSON supports review automation.
- Practice decks should stay honest, fictional, and private until reviewed.

