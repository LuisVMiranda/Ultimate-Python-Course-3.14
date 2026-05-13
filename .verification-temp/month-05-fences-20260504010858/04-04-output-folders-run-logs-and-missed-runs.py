from dataclasses import dataclass
from datetime import date, timedelta


@dataclass(frozen=True)
class RunStatus:
    run_date: str
    status: str
    output_name: str


def expected_dates(start: date, end: date) -> list[str]:
    if end < start:
        raise ValueError("end must not be before start")
    current = start
    dates: list[str] = []
    while current <= end:
        if current.weekday() < 5:
            dates.append(current.isoformat())
        current += timedelta(days=1)
    return dates


def find_missed_runs(expected: list[str], records: list[RunStatus]) -> list[str]:
    accounted_for = {
        record.run_date
        for record in records
        if record.status in {"success", "skipped"}
    }
    return [run_date for run_date in expected if run_date not in accounted_for]


records = [
    RunStatus(run_date="2026-05-04", status="success", output_name="2026-05-04-daily.md"),
    RunStatus(run_date="2026-05-05", status="skipped", output_name=""),
]

planned = expected_dates(date(2026, 5, 4), date(2026, 5, 6))
print(find_missed_runs(planned, records))

