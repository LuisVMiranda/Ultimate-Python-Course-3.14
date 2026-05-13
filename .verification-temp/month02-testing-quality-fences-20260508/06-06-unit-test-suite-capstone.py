from __future__ import annotations

import argparse
from dataclasses import dataclass
import sys
import unittest


ALLOWED_PRIORITIES = {"Low", "Normal", "High"}


@dataclass(frozen=True)
class TicketSummary:
    code: str
    priority: str
    wait_days: int
    service_level: str


def normalize_ticket_code(raw_code: str) -> str:
    cleaned = raw_code.strip().upper().replace(" ", "-")
    if not cleaned:
        raise ValueError("ticket code is required")
    if len(cleaned) > 16:
        raise ValueError("ticket code must be 16 characters or fewer")
    if not cleaned.startswith("TICKET-"):
        cleaned = f"TICKET-{cleaned}"
    return cleaned


def normalize_priority(priority: str) -> str:
    cleaned = priority.strip().title()
    if cleaned not in ALLOWED_PRIORITIES:
        raise ValueError("priority must be Low, Normal, or High")
    return cleaned


def classify_service_level(priority: str, wait_days: int) -> str:
    cleaned_priority = normalize_priority(priority)
    if wait_days < 0:
        raise ValueError("wait days cannot be negative")
    if wait_days > 30:
        raise ValueError("wait days is outside the review window")
    if cleaned_priority == "High" and wait_days >= 2:
        return "Needs review"
    if wait_days >= 5:
        return "Needs review"
    return "On track"


def build_ticket_summary(raw_code: str, priority: str, wait_days: int) -> TicketSummary:
    cleaned_priority = normalize_priority(priority)
    return TicketSummary(
        code=normalize_ticket_code(raw_code),
        priority=cleaned_priority,
        wait_days=wait_days,
        service_level=classify_service_level(cleaned_priority, wait_days),
    )


def format_summary(summary: TicketSummary) -> str:
    return f"{summary.code} | {summary.priority} | {summary.wait_days} day(s) | {summary.service_level}"


class ServiceTicketSuiteTests(unittest.TestCase):
    def test_normalizes_ticket_code(self) -> None:
        code = normalize_ticket_code(" 42 ")

        self.assertEqual(code, "TICKET-42")
        self.assertStartsWith(code, "TICKET-")

    def test_keeps_existing_ticket_prefix(self) -> None:
        self.assertEqual(normalize_ticket_code(" ticket-100 "), "TICKET-100")

    def test_rejects_blank_ticket_code(self) -> None:
        with self.assertRaisesRegex(ValueError, "ticket code is required"):
            normalize_ticket_code("   ")

    def test_normalizes_priority(self) -> None:
        self.assertEqual(normalize_priority(" high "), "High")
        self.assertIn(normalize_priority("normal"), ALLOWED_PRIORITIES)

    def test_rejects_unknown_priority(self) -> None:
        with self.assertRaisesRegex(ValueError, "priority must be"):
            normalize_priority("Urgent")

    def test_classifies_service_level_boundaries(self) -> None:
        self.assertEqual(classify_service_level("High", 1), "On track")
        self.assertEqual(classify_service_level("High", 2), "Needs review")
        self.assertEqual(classify_service_level("Normal", 5), "Needs review")

    def test_rejects_invalid_wait_days(self) -> None:
        with self.assertRaisesRegex(ValueError, "cannot be negative"):
            classify_service_level("Low", -1)
        with self.assertRaisesRegex(ValueError, "outside the review window"):
            classify_service_level("Low", 40)

    def test_builds_summary_object_shape(self) -> None:
        summary = build_ticket_summary("demo 7", "normal", 3)

        self.assertHasAttr(summary, "code")
        self.assertHasAttr(summary, "service_level")
        self.assertEqual(summary.priority, "Normal")
        self.assertEqual(summary.service_level, "On track")

    def test_formats_summary_for_demo_output(self) -> None:
        summary = TicketSummary("TICKET-7", "High", 2, "Needs review")

        self.assertEqual(format_summary(summary), "TICKET-7 | High | 2 day(s) | Needs review")
        self.assertEndsWith(format_summary(summary), "Needs review")


def run_tests() -> int:
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(ServiceTicketSuiteTests)
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    return 0 if result.wasSuccessful() else 1


def run_demo() -> None:
    summary = build_ticket_summary("demo 7", "high", 2)
    print(format_summary(summary))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Demonstrate a small unittest-backed ticket suite.")
    parser.add_argument("--test", action="store_true", help="run the unit test suite")
    args = parser.parse_args(argv)

    if args.test:
        return run_tests()

    run_demo()
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
