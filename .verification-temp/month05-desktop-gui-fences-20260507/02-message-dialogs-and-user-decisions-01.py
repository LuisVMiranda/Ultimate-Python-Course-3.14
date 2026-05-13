from dataclasses import dataclass


@dataclass(frozen=True)
class CloseDecision:
    has_unsaved_changes: bool
    user_answer: bool | None


def decide_close_action(decision: CloseDecision) -> str:
    if not decision.has_unsaved_changes:
        return "close"
    if decision.user_answer is True:
        return "save_then_close"
    if decision.user_answer is False:
        return "close_without_saving"
    return "cancel"


def describe_action(action: str) -> str:
    labels = {
        "close": "Close the window.",
        "save_then_close": "Save the document, then close.",
        "close_without_saving": "Close and discard unsaved edits.",
        "cancel": "Keep the window open.",
    }
    try:
        return labels[action]
    except KeyError as exc:
        raise ValueError(f"Unknown close action: {action}") from exc


def main() -> None:
    examples = [
        CloseDecision(False, None),
        CloseDecision(True, True),
        CloseDecision(True, False),
        CloseDecision(True, None),
    ]
    for example in examples:
        action = decide_close_action(example)
        print(f"{example} -> {describe_action(action)}")


if __name__ == "__main__":
    main()