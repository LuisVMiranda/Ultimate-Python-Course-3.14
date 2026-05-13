from datetime import datetime, time
from zoneinfo import ZoneInfo
import unittest


BUSINESS_ZONE = ZoneInfo("America/Sao_Paulo")


def is_due(now: datetime, run_at: time) -> bool:
    if now.tzinfo is None or now.tzinfo.utcoffset(now) is None:
        raise ValueError("now must be timezone-aware")
    local_now = now.astimezone(BUSINESS_ZONE)
    scheduled_today = datetime.combine(local_now.date(), run_at, tzinfo=BUSINESS_ZONE)
    return local_now >= scheduled_today


class ScheduleDecisionTests(unittest.TestCase):
    def test_not_due_before_run_time(self) -> None:
        now = datetime(2026, 5, 4, 7, 59, tzinfo=BUSINESS_ZONE)

        self.assertFalse(is_due(now, time(8, 0)))

    def test_due_at_run_time(self) -> None:
        now = datetime(2026, 5, 4, 8, 0, tzinfo=BUSINESS_ZONE)

        self.assertTrue(is_due(now, time(8, 0)))

    def test_rejects_naive_datetime(self) -> None:
        now = datetime(2026, 5, 4, 8, 0)

        with self.assertRaises(ValueError):
            is_due(now, time(8, 0))


if __name__ == "__main__":
    unittest.main()

