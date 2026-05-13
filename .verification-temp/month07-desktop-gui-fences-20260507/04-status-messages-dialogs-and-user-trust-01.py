from dataclasses import dataclass


@dataclass(frozen=True)
class Feedback:
    surface: str
    title: str
    message: str
    next_action: str


def success(message: str) -> Feedback:
    return Feedback(
        surface="status",
        title="Done",
        message=message,
        next_action="Continue working.",
    )


def recoverable_error(title: str, message: str, hint: str) -> Feedback:
    return Feedback(
        surface="status",
        title=title,
        message=message,
        next_action=hint,
    )


def destructive_confirmation(item_name: str) -> Feedback:
    cleaned = item_name.strip() or "selected item"
    return Feedback(
        surface="dialog",
        title="Confirm replacement",
        message=f"Replace {cleaned}?",
        next_action="Ask the user before replacing existing content.",
    )


def format_status(feedback: Feedback) -> str:
    return f"{feedback.title}: {feedback.message} {feedback.next_action}"


def demo() -> None:
    messages = [
        success("Cleaned copy saved."),
        recoverable_error("Unsupported file", "Choose a .txt file.", "Select another local file."),
        destructive_confirmation("fictional-report.txt"),
    ]
    for item in messages:
        print(f"{item.surface}: {format_status(item)}")


if __name__ == "__main__":
    demo()