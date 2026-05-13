from dataclasses import dataclass


@dataclass(frozen=True)
class CodeReadingCard:
    prompt: str
    expected_output: str
    key_steps: tuple[str, ...]
    explanation: str


def review_explanation(card: CodeReadingCard) -> list[str]:
    missing: list[str] = []
    lowered = card.explanation.lower()
    for step in card.key_steps:
        if step.lower() not in lowered:
            missing.append(step)
    if card.expected_output.lower() not in lowered:
        missing.append("expected output")
    return missing


card = CodeReadingCard(
    prompt="Trace a loop that counts completed fictional tasks.",
    expected_output="2",
    key_steps=("starts at zero", "increments for done", "skips blocked"),
    explanation=(
        "The counter starts at zero. It increments for done tasks and skips blocked tasks, "
        "so the expected output is 2."
    ),
)

missing_steps = review_explanation(card)
print("ready" if not missing_steps else missing_steps)