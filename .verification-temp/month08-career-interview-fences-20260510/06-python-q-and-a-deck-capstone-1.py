from dataclasses import dataclass
from pathlib import Path
from collections import Counter
import argparse
import json
import unittest


VALID_CATEGORIES = {"concept", "code-reading", "behavioral"}
PRIVATE_MARKERS = ("password", "api key", "secret", "real customer", "private repo", "home address")
INFLATED_MARKERS = ("guaranteed", "perfect", "production ready", "job ready", "certified")
SAFE_OUTPUT_PREFIX = Path("generated")


@dataclass(frozen=True)
class QACard:
    category: str
    question: str
    answer: str
    evidence: str
    boundary: str
    follow_up: str


@dataclass(frozen=True)
class DeckReview:
    blockers: tuple[str, ...]
    warnings: tuple[str, ...]
    category_counts: dict[str, int]

    @property
    def ready_for_practice(self) -> bool:
        return not self.blockers


def demo_cards() -> tuple[QACard, ...]:
    return (
        QACard(
            category="concept",
            question="What is a Python function?",
            answer="A function is a named reusable action that can take inputs, do work, and return a result.",
            evidence="In a fictional learning-log project, validation and report formatting lived in separate functions.",
            boundary="This answer does not prove advanced architecture skill; it explains beginner function use.",
            follow_up="When would you split one large function into smaller functions?",
        ),
        QACard(
            category="code-reading",
            question="How do you trace a loop that counts completed tasks?",
            answer="I identify the starting value, follow each branch, update the counter, and then predict the output.",
            evidence="For a fictional task list, I counted only items marked done and skipped blocked items.",
            boundary="This answer does not prove debugging mastery; it shows a beginner tracing process.",
            follow_up="What would change if the list were empty?",
        ),
        QACard(
            category="behavioral",
            question="Tell me about a time you improved work after feedback.",
            answer="A fictional mentor said my README had features but weak limitations, so I revised the public boundary section.",
            evidence="The revised README included setup steps, known limits, privacy notes, and a safer example.",
            boundary="This answer does not prove job readiness or production review experience.",
            follow_up="What feedback would you ask for next?",
        ),
    )


def card_text(card: QACard) -> str:
    return " ".join(
        [card.category, card.question, card.answer, card.evidence, card.boundary, card.follow_up]
    ).lower()


def review_card(card: QACard) -> tuple[list[str], list[str]]:
    blockers: list[str] = []
    warnings: list[str] = []
    text = card_text(card)

    if card.category not in VALID_CATEGORIES:
        blockers.append(f"{card.question}: invalid category")
    if len(card.question.split()) < 5:
        blockers.append(f"{card.question}: question is too vague")
    if len(card.answer.split()) < 12:
        blockers.append(f"{card.question}: answer needs more explanation")
    if len(card.evidence.split()) < 8:
        blockers.append(f"{card.question}: evidence needs a concrete practice example")
    if "does not prove" not in card.boundary.lower():
        blockers.append(f"{card.question}: boundary should state what the card does not prove")
    if len(card.follow_up.split()) < 5:
        warnings.append(f"{card.question}: follow-up question is thin")

    for marker in PRIVATE_MARKERS:
        if marker in text:
            blockers.append(f"{card.question}: private marker found: {marker}")
    for marker in INFLATED_MARKERS:
        if marker in text:
            blockers.append(f"{card.question}: inflated claim marker found: {marker}")
    return blockers, warnings


def review_deck(cards: tuple[QACard, ...]) -> DeckReview:
    blockers: list[str] = []
    warnings: list[str] = []
    if not cards:
        blockers.append("deck has no cards")
    category_counts = Counter(card.category for card in cards)
    for category in VALID_CATEGORIES:
        if category_counts[category] == 0:
            warnings.append(f"deck has no {category} card")
    for card in cards:
        card_blockers, card_warnings = review_card(card)
        blockers.extend(card_blockers)
        warnings.extend(card_warnings)
    return DeckReview(tuple(blockers), tuple(warnings), dict(category_counts))


def bullet_list(items: tuple[str, ...] | list[str]) -> str:
    if not items:
        return "- None\n"
    return "".join(f"- {item}\n" for item in items)


def render_deck(cards: tuple[QACard, ...], review: DeckReview) -> str:
    lines = [
        "# Python Interview Q&A Deck",
        "",
        f"Ready for practice: {review.ready_for_practice}",
        "",
    ]
    for index, card in enumerate(cards, start=1):
        lines.extend(
            [
                f"## {index}. {card.question}",
                "",
                f"- Category: {card.category}",
                f"- Answer: {card.answer}",
                f"- Evidence: {card.evidence}",
                f"- Boundary: {card.boundary}",
                f"- Follow-up: {card.follow_up}",
                "",
            ]
        )
    lines.extend(["## Review Blockers", "", bullet_list(list(review.blockers))])
    lines.extend(["## Review Warnings", "", bullet_list(list(review.warnings))])
    return "\n".join(lines)


def safe_output_dir(path_text: str) -> Path:
    output_dir = Path(path_text)
    if output_dir.is_absolute() or output_dir.parts[:1] != SAFE_OUTPUT_PREFIX.parts:
        raise ValueError("Output directory must be relative and stay under generated/.")
    return output_dir


def write_outputs(output_dir: Path, cards: tuple[QACard, ...], review: DeckReview) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "python-interview-qa.md").write_text(render_deck(cards, review), encoding="utf-8")
    report = {
        "ready_for_practice": review.ready_for_practice,
        "blockers": list(review.blockers),
        "warnings": list(review.warnings),
        "category_counts": review.category_counts,
        "published": False,
        "hiring_proof": False,
        "certification": False,
    }
    (output_dir / "qa-deck-report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")


class QACapstoneTests(unittest.TestCase):
    def test_demo_deck_is_ready_for_practice(self) -> None:
        review = review_deck(demo_cards())
        self.assertTrue(review.ready_for_practice)

    def test_private_marker_blocks_card(self) -> None:
        card = QACard(
            category="behavioral",
            question="How did you help a project after feedback?",
            answer="I improved a fictional README after a mentor asked for clearer limits.",
            evidence="The answer mentions a real customer by mistake in the evidence section.",
            boundary="This answer does not prove job readiness or production review experience.",
            follow_up="What feedback would you ask for next?",
        )
        review = review_deck((card,))
        self.assertIn(
            "How did you help a project after feedback?: private marker found: real customer",
            review.blockers,
        )

    def test_inflated_marker_blocks_card(self) -> None:
        card = QACard(
            category="concept",
            question="What does a Python function do?",
            answer="A function packages reusable work with inputs and a possible return value for clearer programs.",
            evidence="This perfect answer makes the learner job ready after one practice session.",
            boundary="This answer does not prove advanced architecture skill.",
            follow_up="How would you test a small function?",
        )
        review = review_deck((card,))
        self.assertIn(
            "What does a Python function do?: inflated claim marker found: perfect",
            review.blockers,
        )

    def test_weak_answer_blocks_card(self) -> None:
        card = QACard(
            category="concept",
            question="What is a list in Python?",
            answer="A list stores values.",
            evidence="A fictional report stores rows in order before validation.",
            boundary="This answer does not prove advanced performance knowledge.",
            follow_up="When would a tuple be better?",
        )
        review = review_deck((card,))
        self.assertIn("What is a list in Python?: answer needs more explanation", review.blockers)

    def test_output_directory_must_stay_generated(self) -> None:
        with self.assertRaises(ValueError):
            safe_output_dir("C:/Users/Admin/private-interview-deck")


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate a local Python interview Q&A deck.")
    parser.add_argument("--output", default="generated/month08-career-qa-deck")
    parser.add_argument("--test", action="store_true")
    args = parser.parse_args()

    if args.test:
        suite = unittest.defaultTestLoader.loadTestsFromTestCase(QACapstoneTests)
        result = unittest.TextTestRunner(verbosity=2).run(suite)
        return 0 if result.wasSuccessful() else 1

    cards = demo_cards()
    review = review_deck(cards)
    output_dir = safe_output_dir(args.output)
    write_outputs(output_dir, cards, review)
    print(f"Q&A deck ready for practice: {review.ready_for_practice}")
    print(f"Wrote {output_dir / 'python-interview-qa.md'}")
    return 0 if review.ready_for_practice else 1


if __name__ == "__main__":
    raise SystemExit(main())