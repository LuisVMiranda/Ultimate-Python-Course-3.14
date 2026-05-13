from datetime import datetime, time, timedelta
from zoneinfo import ZoneInfo


BUSINESS_ZONE = ZoneInfo("America/Sao_Paulo")


def next_daily_run(now: datetime, run_at: time) -> datetime:
    if now.tzinfo is None or now.tzinfo.utcoffset(now) is None:
        raise ValueError("now must be timezone-aware")
    if run_at.tzinfo is not None:
        raise ValueError("run_at should be a local wall-clock time without tzinfo")

    local_now = now.astimezone(BUSINESS_ZONE)
    candidate = datetime.combine(local_now.date(), run_at, tzinfo=BUSINESS_ZONE)

    if candidate <= local_now:
        candidate += timedelta(days=1)

    return candidate


morning_run = time(hour=8, minute=0)
example_now = datetime(2026, 5, 4, 7, 30, tzinfo=BUSINESS_ZONE)
print(next_daily_run(example_now, morning_run).isoformat())

