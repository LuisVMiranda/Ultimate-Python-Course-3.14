from __future__ import annotations

import unittest
from dataclasses import dataclass
from datetime import datetime, timezone


@dataclass(frozen=True)
class Alert:
    recipient: str
    subject: str
    body: str


class FakeClock:
    def __init__(self, fixed_time: datetime) -> None:
        self.fixed_time = fixed_time

    def now(self) -> datetime:
        return self.fixed_time


class FakeNotifier:
    def __init__(self) -> None:
        self.sent: list[Alert] = []

    def send(self, alert: Alert) -> None:
        if "\n" in alert.subject:
            raise ValueError("subject must stay on one line")
        self.sent.append(alert)


def build_daily_alert(clock: FakeClock, recipient: str, issue_count: int) -> Alert:
    if "@" not in recipient:
        raise ValueError("recipient must look like an email address")
    today = clock.now().date().isoformat()
    subject = f"Automation report for {today}"
    body = f"{issue_count} item(s) need review."
    return Alert(recipient, subject, body)


def send_daily_alert(clock: FakeClock, notifier: FakeNotifier, recipient: str, issue_count: int) -> None:
    alert = build_daily_alert(clock, recipient, issue_count)
    notifier.send(alert)


class TestDoubleTests(unittest.TestCase):
    def test_fake_clock_makes_subject_predictable(self) -> None:
        clock = FakeClock(datetime(2026, 5, 4, 12, 0, tzinfo=timezone.utc))
        notifier = FakeNotifier()

        send_daily_alert(clock, notifier, "ops@example.com", 3)

        self.assertEqual(notifier.sent[0].subject, "Automation report for 2026-05-04")
        self.assertEqual(notifier.sent[0].recipient, "ops@example.com")

    def test_invalid_recipient_blocks_before_transport(self) -> None:
        clock = FakeClock(datetime(2026, 5, 4, 12, 0, tzinfo=timezone.utc))
        notifier = FakeNotifier()

        with self.assertRaises(ValueError):
            send_daily_alert(clock, notifier, "not-an-email", 3)

        self.assertEqual(notifier.sent, [])

    def test_fake_notifier_keeps_private_delivery_local(self) -> None:
        clock = FakeClock(datetime(2026, 5, 4, 12, 0, tzinfo=timezone.utc))
        notifier = FakeNotifier()

        send_daily_alert(clock, notifier, "qa@example.com", 0)

        self.assertIn("0 item", notifier.sent[0].body)


if __name__ == "__main__":
    unittest.main()
