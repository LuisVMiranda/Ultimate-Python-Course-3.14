from dataclasses import dataclass


@dataclass(frozen=True)
class JobCard:
    name: str
    trigger: str
    input_name: str
    output_pattern: str
    repeat_rule: str
    privacy_rule: str


def describe_job(card: JobCard) -> str:
    return (
        f"{card.name} runs by {card.trigger}. "
        f"It reads {card.input_name}, writes {card.output_pattern}, "
        f"and follows this repeat rule: {card.repeat_rule}."
    )


daily_report = JobCard(
    name="daily task report",
    trigger="weekday schedule at 08:00 local office time",
    input_name="task-events.json",
    output_pattern="reports/YYYY-MM-DD-daily-report.md",
    repeat_rule="skip when today's successful report already used the same input fingerprint",
    privacy_rule="publish counts and categories, not personal names",
)

print(describe_job(daily_report))

