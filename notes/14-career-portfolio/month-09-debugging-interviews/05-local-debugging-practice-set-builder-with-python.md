# Local Debugging Practice Set Builder With Python

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Represent debugging practice prompts as structured Python data.
- Validate prompt quality before writing a shareable study file.
- Generate a local Markdown practice set from fictional examples.
- Keep debugging practice away from secrets, real users, and live systems.

## 🧠 Layman Explanation

A practice set builder is a small organizer. Instead of keeping random notes like "fix list bug," it asks each prompt to include the bug symptom, reproduction steps, likely cause, test idea, and safety boundary. That turns practice into repeatable interview preparation.

> Key mental model: a good practice prompt teaches the debugging process, not just the final answer.

## 🌍 Why This Matters

Interview preparation gets stronger when your examples are structured. You can review them, improve weak prompts, and practice explaining the same bug from multiple angles. In real career work, this also helps you avoid accidentally sharing private data while preparing public portfolio material.

| Prompt Field | Why It Matters | Weak Example |
|---|---|---|
| Symptom | Gives the visible failure | "Broken." |
| Reproduction | Makes it repeatable | "Sometimes happens." |
| Suspected cause | Guides reasoning | "Python is weird." |
| Regression test idea | Connects fix to proof | "Try it again." |
| Safety boundary | Protects privacy | "Use real customer export." |

## 📚 Concept Walkthrough

A practice builder should reject prompts that are unsafe or too vague. For this month, a valid card needs:

- A fictional scenario.
- A specific symptom.
- At least two reproduction steps.
- A suspected cause stated as a hypothesis.
- A regression test idea.
- A safety boundary.
- No private markers or hiring overclaims.

This does not replace live practice. It gives you a clean study artifact that is safe to revise and discuss.

## 💻 Code Example

```python
from dataclasses import dataclass
from pathlib import Path


PRIVATE_MARKERS = ("password", "secret", "token", "customer export")
INFLATED_CLAIMS = ("guarantees hiring", "proves job-ready", "certified")


@dataclass(frozen=True)
class DebugPracticeCard:
    title: str
    symptom: str
    reproduction_steps: tuple[str, ...]
    suspected_cause: str
    regression_test_idea: str
    safety_boundary: str


def validate_card(card: DebugPracticeCard) -> list[str]:
    issues: list[str] = []
    combined = " ".join(
        [
            card.title,
            card.symptom,
            " ".join(card.reproduction_steps),
            card.suspected_cause,
            card.regression_test_idea,
            card.safety_boundary,
        ]
    ).lower()

    if len(card.reproduction_steps) < 2:
        issues.append("Add at least two reproduction steps.")
    if "test" not in card.regression_test_idea.lower():
        issues.append("Name a regression test idea.")
    if "fictional" not in combined and "sanitized" not in combined:
        issues.append("Say that the data is fictional or sanitized.")
    if any(marker in combined for marker in PRIVATE_MARKERS):
        issues.append("Remove private or credential-like details.")
    if any(claim in combined for claim in INFLATED_CLAIMS):
        issues.append("Remove inflated career claims.")
    return issues


def render_practice_set(cards: list[DebugPracticeCard]) -> str:
    lines = ["# Debugging Practice Set", ""]
    for card in cards:
        issues = validate_card(card)
        status = "ready" if not issues else "needs revision"
        lines.extend(
            [
                f"## {card.title}",
                f"- Status: {status}",
                f"- Symptom: {card.symptom}",
                "- Reproduction:",
            ]
        )
        lines.extend(f"  {index}. {step}" for index, step in enumerate(card.reproduction_steps, 1))
        lines.extend(
            [
                f"- Suspected cause: {card.suspected_cause}",
                f"- Regression test idea: {card.regression_test_idea}",
                f"- Safety boundary: {card.safety_boundary}",
                "",
            ]
        )
    return "\n".join(lines)


if __name__ == "__main__":
    output_dir = Path("generated/month09-debugging-builder")
    output_dir.mkdir(parents=True, exist_ok=True)
    cards = [
        DebugPracticeCard(
            title="Empty checklist count",
            symptom="A fictional checklist summary shows zero completed items.",
            reproduction_steps=("Create two fictional completed items.", "Run the summary function."),
            suspected_cause="The filter checks the wrong status field.",
            regression_test_idea="Add a test for two completed fictional items.",
            safety_boundary="Use fictional task names only.",
        )
    ]
    output_path = output_dir / "debugging-practice-set.md"
    output_path.write_text(render_practice_set(cards), encoding="utf-8")
    print(output_path)
```

The builder writes only local generated files. It does not connect to real repositories, hiring systems, customer data, or private issue trackers.

## ⚠️ Common Mistakes

- Building practice cards from private work incidents.
- Leaving out reproduction steps.
- Treating a suspected cause as proven before testing.
- Creating a prompt that asks the learner to use a live system.
- Claiming that a generated practice set guarantees interview success.

## 💡 Reminder

Practice prompts should be safe enough to share and specific enough to debug.

## 🧼 Clean-Code Lens

- Use a dataclass to make required fields explicit.
- Keep validation separate from rendering.
- Use `pathlib` for local output paths.
- Prefer tuples for fixed reproduction steps in the card data.
- Report weak cards instead of silently producing misleading study material.

## 🧪 Practice Tasks

1. Add a second fictional practice card about a sorting bug.
2. Make the validator reject cards with an empty symptom.
3. Add a report line that lists validation issues below weak cards.
4. Explain why the builder should not use live project data.
5. Write a safety boundary for a portfolio debugging prompt.

## ✅ Knowledge Check

1. Why use structured fields for debugging practice cards?
2. What makes reproduction steps stronger than a vague symptom?
3. Why should suspected causes be treated as hypotheses?
4. What private markers should practice material avoid?
5. Why is local output safer than live platform automation for this lesson?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: completeness, review, repeatable practice
END

QUESTION 2
BEGIN
  CONSIDER: repeatable path, evidence, future test
END

QUESTION 3
BEGIN
  WATCH: assumption, proof, regression test
END

QUESTION 4
BEGIN
  CONSIDER: credentials, real users, private exports, employer details
END

QUESTION 5
BEGIN
  CONSIDER: no accounts, no secrets, deterministic files, beginner safety
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 documentation: pathlib](https://docs.python.org/3.14/library/pathlib.html)
- [Official Python 3.14 documentation: String Methods](https://docs.python.org/3.14/library/stdtypes.html#string-methods)

## 🧭 Takeaways

- Structured practice cards make debugging preparation easier to review.
- Validation protects against vague, unsafe, and overconfident prompts.
- Local generated files are enough for this beginner career workflow.
- A practice set supports preparation; it does not certify interview readiness.

