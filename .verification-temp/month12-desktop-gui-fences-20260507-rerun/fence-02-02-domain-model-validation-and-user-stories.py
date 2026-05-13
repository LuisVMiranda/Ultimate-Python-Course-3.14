from __future__ import annotations

from dataclasses import dataclass


ALLOWED_PRIORITIES = {"Low", "Medium", "High"}
ALLOWED_STATUSES = {"Open", "Waiting", "Resolved"}


@dataclass(frozen=True)
class ServiceCase:
    title: str
    priority: str
    status: str
    note: str = ""


def clean_text(value: str) -> str:
    return " ".join(value.strip().split())


def build_case(title: str, priority: str, status: str, note: str = "") -> ServiceCase:
    cleaned_title = clean_text(title)
    cleaned_priority = clean_text(priority).title()
    cleaned_status = clean_text(status).title()
    cleaned_note = note.strip()

    if not cleaned_title:
        raise ValueError("Title is required.")
    if cleaned_priority not in ALLOWED_PRIORITIES:
        raise ValueError("Priority must be Low, Medium, or High.")
    if cleaned_status not in ALLOWED_STATUSES:
        raise ValueError("Status must be Open, Waiting, or Resolved.")
    if len(cleaned_note) > 240:
        raise ValueError("Note must stay under 240 characters.")

    return ServiceCase(
        title=cleaned_title,
        priority=cleaned_priority,
        status=cleaned_status,
        note=cleaned_note,
    )


def display_label(case: ServiceCase) -> str:
    return f"{case.priority.upper()} | {case.status}: {case.title}"


def main() -> None:
    case = build_case(
        title="  printer   offline near reception  ",
        priority="high",
        status="open",
        note="Fictional example for a local desktop tracker.",
    )
    print(display_label(case))


if __name__ == "__main__":
    main()
