# Practice Debugging Set Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Build a local debugging practice set generator.
- Validate debugging cards for completeness, safety, and honest claims.
- Write Markdown and JSON review artifacts with Python.
- Run deterministic tests for clean, weak, unsafe, and inflated cards.

## 🧠 Layman Explanation

This capstone is your debugging interview practice workshop. You feed it fictional bug cards, it checks whether each card is specific and safe, and it writes a practice set you can use for spoken interview rehearsal.

> Key mental model: the capstone does not make you interview-ready by itself; it gives you a clean way to practice the habits that interviews reward.

## 🌍 Why This Matters

A junior developer candidate often needs to show more than finished projects. They need to explain how they think when code fails. This capstone turns that skill into a visible local artifact while keeping the boundary clear: no private work stories, no secrets, no live accounts, and no guarantee language.

| Capstone Part | Professional Habit | Safety Boundary |
|---|---|---|
| Card validation | Complete reasoning before practice | Reject private markers. |
| Markdown output | Human-readable preparation | Use fictional scenarios. |
| JSON report | Machine-readable review | Store only local generated files. |
| Tests | Repeatable confidence | Do not claim production or hiring proof. |

## 📚 Concept Walkthrough

The generator will:

1. Define each debugging prompt as a dataclass.
2. Validate required fields and safety language.
3. Render a Markdown practice file.
4. Render a JSON report of card statuses.
5. Run `unittest` checks when called with `--test`.

This is a career-and-portfolio project, not a live debugging platform. The best next step after generation is spoken practice: explain each prompt out loud using symptom, reproduction, cause hypothesis, fix idea, test idea, and limitation.

## 💻 Code Example

```python
import argparse
import json
import unittest
from dataclasses import asdict, dataclass
from pathlib import Path


PRIVATE_MARKERS = ("password", "secret", "token", "real customer", "employer export")
UNSAFE_ACTIONS = ("run against production", "scrape real users", "disable logging")
INFLATED_CLAIMS = ("guarantees hiring", "proves job-ready", "certified", "approval")


@dataclass(frozen=True)
class DebuggingCard:
    title: str
    symptom: str
    reproduction_steps: tuple[str, ...]
    suspected_cause: str
    fix_strategy: str
    regression_test_idea: str
    limitation: str
    safety_boundary: str


def find_blocked_terms(text: str, blocked_terms: tuple[str, ...]) -> list[str]:
    lowered = text.lower()
    return [term for term in blocked_terms if term in lowered]


def validate_card(card: DebuggingCard) -> list[str]:
    issues: list[str] = []
    combined = " ".join(
        [
            card.title,
            card.symptom,
            " ".join(card.reproduction_steps),
            card.suspected_cause,
            card.fix_strategy,
            card.regression_test_idea,
            card.limitation,
            card.safety_boundary,
        ]
    )
    lowered = combined.lower()

    required_fields = {
        "title": card.title,
        "symptom": card.symptom,
        "suspected_cause": card.suspected_cause,
        "fix_strategy": card.fix_strategy,
        "regression_test_idea": card.regression_test_idea,
        "limitation": card.limitation,
        "safety_boundary": card.safety_boundary,
    }
    for field_name, value in required_fields.items():
        if not value.strip():
            issues.append(f"Missing {field_name}.")

    if len(card.reproduction_steps) < 2:
        issues.append("Add at least two reproduction steps.")
    if "test" not in card.regression_test_idea.lower():
        issues.append("Regression test idea must explicitly mention a test.")
    if "fictional" not in lowered and "sanitized" not in lowered:
        issues.append("Card must say the data is fictional or sanitized.")
    if find_blocked_terms(combined, PRIVATE_MARKERS):
        issues.append("Remove private or credential-like details.")
    if find_blocked_terms(combined, UNSAFE_ACTIONS):
        issues.append("Remove unsafe live-system instructions.")
    if find_blocked_terms(combined, INFLATED_CLAIMS):
        issues.append("Remove inflated career or approval claims.")
    return issues


def card_status(card: DebuggingCard) -> dict[str, object]:
    issues = validate_card(card)
    return {
        "title": card.title,
        "status": "ready" if not issues else "needs_revision",
        "issue_count": len(issues),
        "issues": issues,
    }


def render_markdown(cards: list[DebuggingCard]) -> str:
    lines = [
        "# Debugging Interview Practice Set",
        "",
        "Use these fictional cards to rehearse symptom, reproduction, cause, fix, test, and limitation explanations.",
        "",
    ]
    for card in cards:
        status = card_status(card)
        lines.extend(
            [
                f"## {card.title}",
                f"- Status: {status['status']}",
                f"- Symptom: {card.symptom}",
                "- Reproduction steps:",
            ]
        )
        lines.extend(f"  {index}. {step}" for index, step in enumerate(card.reproduction_steps, 1))
        lines.extend(
            [
                f"- Suspected cause: {card.suspected_cause}",
                f"- Fix strategy: {card.fix_strategy}",
                f"- Regression test idea: {card.regression_test_idea}",
                f"- Limitation: {card.limitation}",
                f"- Safety boundary: {card.safety_boundary}",
            ]
        )
        if status["issues"]:
            lines.append("- Revision notes:")
            lines.extend(f"  - {issue}" for issue in status["issues"])
        lines.append("")
    return "\n".join(lines)


def default_cards() -> list[DebuggingCard]:
    return [
        DebuggingCard(
            title="Fictional invoice total skips discount",
            symptom="A fictional invoice summary ignores a valid discount.",
            reproduction_steps=(
                "Create a sanitized invoice with subtotal 5000 cents.",
                "Apply a 500-cent fictional discount.",
                "Compare the expected 4500 cents with the actual output.",
            ),
            suspected_cause="The total function calculates subtotal but never subtracts the discount.",
            fix_strategy="Subtract the validated discount after calculating the subtotal.",
            regression_test_idea="Add a unit test for subtotal 5000 and discount 500.",
            limitation="This test covers one discount path, not every currency or tax rule.",
            safety_boundary="Use fictional invoice data only.",
        ),
        DebuggingCard(
            title="Fictional task filter keeps archived items",
            symptom="A fictional dashboard shows archived tasks as active.",
            reproduction_steps=(
                "Create sanitized task rows with active and archived statuses.",
                "Run the active-task filter.",
                "Check that archived rows are not included.",
            ),
            suspected_cause="The filter checks for deleted tasks but not archived tasks.",
            fix_strategy="Require status to equal active before displaying the task.",
            regression_test_idea="Add a test with one active and one archived fictional task.",
            limitation="This does not prove permission or pagination behavior.",
            safety_boundary="Use fictional task names and no private project boards.",
        ),
    ]


def write_outputs(cards: list[DebuggingCard], output_dir: Path) -> tuple[Path, Path]:
    output_dir.mkdir(parents=True, exist_ok=True)
    markdown_path = output_dir / "debugging-practice-set.md"
    report_path = output_dir / "debugging-set-report.json"
    markdown_path.write_text(render_markdown(cards), encoding="utf-8")
    report = {
        "cards": [card_status(card) for card in cards],
        "source": "fictional local practice data",
        "claim_boundary": "practice support only, not hiring proof or approval",
    }
    report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    return markdown_path, report_path


class DebuggingSetTests(unittest.TestCase):
    def test_clean_card_is_ready(self) -> None:
        card = default_cards()[0]
        self.assertEqual(validate_card(card), [])

    def test_card_needs_two_reproduction_steps(self) -> None:
        card = DebuggingCard(
            title="Weak prompt",
            symptom="A fictional result is wrong.",
            reproduction_steps=("Run it once.",),
            suspected_cause="The condition may be inverted.",
            fix_strategy="Review the condition.",
            regression_test_idea="Add a test for the inverted condition.",
            limitation="This covers only one path.",
            safety_boundary="Use fictional data only.",
        )
        self.assertIn("Add at least two reproduction steps.", validate_card(card))

    def test_private_marker_is_rejected(self) -> None:
        card = default_cards()[0]
        unsafe = DebuggingCard(**{**asdict(card), "safety_boundary": "Use real customer token."})
        self.assertIn("Remove private or credential-like details.", validate_card(unsafe))

    def test_unsafe_action_is_rejected(self) -> None:
        card = default_cards()[0]
        unsafe = DebuggingCard(**{**asdict(card), "fix_strategy": "Run against production to see the bug."})
        self.assertIn("Remove unsafe live-system instructions.", validate_card(unsafe))

    def test_inflated_claim_is_rejected(self) -> None:
        card = default_cards()[0]
        inflated = DebuggingCard(**{**asdict(card), "limitation": "This proves job-ready debugging."})
        self.assertIn("Remove inflated career or approval claims.", validate_card(inflated))


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate a local debugging interview practice set.")
    parser.add_argument("--test", action="store_true", help="Run deterministic tests instead of writing files.")
    parser.add_argument(
        "--output-dir",
        default="generated/month09-career-debugging-set",
        help="Local folder for generated practice artifacts.",
    )
    args = parser.parse_args()

    if args.test:
        unittest.main(argv=["debugging-set-tests"], exit=False)
        return

    markdown_path, report_path = write_outputs(default_cards(), Path(args.output_dir))
    print(f"Wrote {markdown_path}")
    print(f"Wrote {report_path}")


if __name__ == "__main__":
    main()
```

## ⚠️ Common Mistakes

- Generating practice material from real incident notes.
- Forgetting to include a limitation for each debugging card.
- Writing a regression test idea that does not mention what behavior should be tested.
- Treating the generated report as proof of hiring readiness.
- Allowing unsafe live-system instructions in beginner practice.

## 💡 Reminder

The capstone is strongest when the generated cards are safe, specific, and honest about what they prove.

## 🧼 Clean-Code Lens

- Keep validation, rendering, output writing, and tests in separate functions.
- Use deterministic default data so tests remain predictable.
- Write generated artifacts to a local `generated/` folder.
- Check blocked terms in all learner-visible text.
- Use `unittest` for repeatable behavior checks.

## 🧪 Practice Tasks

1. Add a third fictional card about a sorting bug in a project list.
2. Add validation for an empty `fix_strategy`.
3. Add a Markdown section that asks the learner to explain the bug out loud.
4. Run the capstone with `--test` and explain one assertion.
5. Write a one-paragraph limitation statement for the generated practice set.

## ✅ Knowledge Check

1. What files does the capstone generate in normal mode?
2. Why does the validator reject private markers?
3. Why should each card include a regression test idea?
4. What does `--test` change about the program behavior?
5. Why is "practice support only" a better claim than "proves job-ready"?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: Markdown practice set, JSON report, local generated folder
END

QUESTION 2
BEGIN
  CONSIDER: privacy, credentials, real users, public sharing risk
END

QUESTION 3
BEGIN
  CONSIDER: old bug, repeatable proof, future protection
END

QUESTION 4
BEGIN
  CONSIDER: runs unittest, no artifact writing goal, deterministic checks
END

QUESTION 5
BEGIN
  WATCH: overclaiming, honest boundary, interview preparation
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: argparse](https://docs.python.org/3.14/library/argparse.html)
- [Official Python 3.14 documentation: json](https://docs.python.org/3.14/library/json.html)
- [Official Python 3.14 documentation: pathlib](https://docs.python.org/3.14/library/pathlib.html)
- [Official Python 3.14 documentation: unittest](https://docs.python.org/3.14/library/unittest.html)
- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)

## 🧭 Takeaways

- A debugging practice set should teach process, not memorize answers.
- Validation helps keep career artifacts safe and honest.
- Regression test ideas connect debugging stories to engineering proof.
- The generated set supports practice; it does not certify job readiness.

