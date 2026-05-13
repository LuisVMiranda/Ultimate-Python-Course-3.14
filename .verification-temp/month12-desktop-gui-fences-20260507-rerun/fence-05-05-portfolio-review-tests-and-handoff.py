from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ReviewItem:
    area: str
    question: str
    evidence: str


def desktop_capstone_review() -> list[ReviewItem]:
    return [
        ReviewItem("Correctness", "Do model and repository tests pass?", "Run --test"),
        ReviewItem("Privacy", "Is all data fictional and local?", "Read README storage note"),
        ReviewItem("Accessibility", "Can the form be used with the keyboard?", "Manual GUI checklist"),
        ReviewItem("Responsiveness", "Do callbacks avoid slow work?", "Inspect callback bodies"),
        ReviewItem("Packaging", "Is GUI launch explicit?", "Run default command and --show separately"),
        ReviewItem("Handoff", "Can a reviewer run it without guessing?", "README commands"),
    ]


def format_review(items: list[ReviewItem]) -> str:
    lines = ["Desktop capstone review:"]
    for item in items:
        lines.append(f"- {item.area}: {item.question} Evidence: {item.evidence}.")
    return "\n".join(lines)


def main() -> None:
    print(format_review(desktop_capstone_review()))


if __name__ == "__main__":
    main()
