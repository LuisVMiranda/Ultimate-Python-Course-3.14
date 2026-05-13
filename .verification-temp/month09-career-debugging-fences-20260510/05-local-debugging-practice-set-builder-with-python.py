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
