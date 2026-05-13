from __future__ import annotations

import argparse
import cProfile
import io
import pstats
import tracemalloc
from dataclasses import dataclass
from pstats import SortKey


@dataclass(frozen=True)
class Ticket:
    ticket_id: str
    status: str
    owner: str
    minutes_open: int


@dataclass(frozen=True)
class ProfileResult:
    ticket_count: int
    report: str
    profiler_summary: str
    current_traced_bytes: int
    peak_traced_bytes: int


def build_tickets(count: int) -> list[Ticket]:
    if count <= 0:
        raise ValueError("count must be positive")
    statuses = ("new", "triaged", "waiting", "resolved")
    return [
        Ticket(
            ticket_id=f"TICKET-{number:05d}",
            status=statuses[number % len(statuses)],
            owner=f"agent-{number % 7}",
            minutes_open=10 + (number % 360),
        )
        for number in range(count)
    ]


def age_bucket(minutes_open: int) -> str:
    if minutes_open < 0:
        raise ValueError("minutes_open must not be negative")
    if minutes_open < 60:
        return "under-1-hour"
    if minutes_open < 240:
        return "same-day"
    return "needs-review"


def build_ticket_report(tickets: list[Ticket]) -> str:
    if not tickets:
        raise ValueError("at least one ticket is required")
    status_counts: dict[str, int] = {}
    bucket_counts: dict[str, int] = {}
    for ticket in tickets:
        status_counts[ticket.status] = status_counts.get(ticket.status, 0) + 1
        bucket = age_bucket(ticket.minutes_open)
        bucket_counts[bucket] = bucket_counts.get(bucket, 0) + 1

    lines = ["Ticket Report", "=============", "Statuses:"]
    lines.extend(f"- {status}: {count}" for status, count in sorted(status_counts.items()))
    lines.append("Age buckets:")
    lines.extend(f"- {bucket}: {count}" for bucket, count in sorted(bucket_counts.items()))
    return "\n".join(lines)


def profile_workload(ticket_count: int) -> ProfileResult:
    tickets = build_tickets(ticket_count)
    profiler = cProfile.Profile()
    tracemalloc.start()
    profiler.enable()
    report = build_ticket_report(tickets)
    profiler.disable()
    current, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    stream = io.StringIO()
    stats = pstats.Stats(profiler, stream=stream)
    stats.strip_dirs().sort_stats(SortKey.CUMULATIVE).print_stats(8)
    return ProfileResult(
        ticket_count=ticket_count,
        report=report,
        profiler_summary=stream.getvalue(),
        current_traced_bytes=current,
        peak_traced_bytes=peak,
    )


def build_performance_report(result: ProfileResult) -> str:
    if result.peak_traced_bytes < result.current_traced_bytes:
        raise ValueError("peak traced bytes must be at least current traced bytes")
    profile_lines = [
        line for line in result.profiler_summary.splitlines()
        if "function calls" in line or "build_ticket_report" in line or "age_bucket" in line
    ]
    profile_excerpt = "\n".join(profile_lines[:5]) or "No matching profiler rows found."
    return "\n".join(
        [
            "Profiled Script Report",
            "======================",
            f"Workload: fictional support-ticket report for {result.ticket_count} local rows.",
            "Observation: cProfile collected function-level timing for the report builder.",
            f"Observation: peak traced Python allocations were {result.peak_traced_bytes} bytes.",
            "Limit: these are local observations, not production guarantees.",
            "Recommendation: inspect repeated helper calls before changing architecture.",
            "",
            "Profiler excerpt:",
            profile_excerpt,
        ]
    )


def run_demo() -> int:
    result = profile_workload(5_000)
    print(build_performance_report(result))
    return 0


def test_build_tickets_rejects_bad_count() -> None:
    try:
        build_tickets(0)
    except ValueError as exc:
        assert "positive" in str(exc)
    else:
        raise AssertionError("expected ValueError")


def test_age_bucket_boundaries() -> None:
    assert age_bucket(0) == "under-1-hour"
    assert age_bucket(59) == "under-1-hour"
    assert age_bucket(60) == "same-day"
    assert age_bucket(240) == "needs-review"


def test_build_ticket_report_requires_tickets() -> None:
    try:
        build_ticket_report([])
    except ValueError as exc:
        assert "ticket" in str(exc)
    else:
        raise AssertionError("expected ValueError")


def test_build_ticket_report_includes_sections() -> None:
    report = build_ticket_report(build_tickets(12))
    assert "Statuses:" in report
    assert "Age buckets:" in report


def test_build_performance_report_includes_limits() -> None:
    result = ProfileResult(
        ticket_count=3,
        report="Ticket Report",
        profiler_summary="3 function calls\nbuild_ticket_report\nage_bucket",
        current_traced_bytes=10,
        peak_traced_bytes=20,
    )
    report = build_performance_report(result)
    assert "fictional" in report
    assert "local observations" in report
    assert "Recommendation" in report


def test_build_performance_report_rejects_invalid_memory() -> None:
    result = ProfileResult(
        ticket_count=3,
        report="Ticket Report",
        profiler_summary="",
        current_traced_bytes=30,
        peak_traced_bytes=20,
    )
    try:
        build_performance_report(result)
    except ValueError as exc:
        assert "peak" in str(exc)
    else:
        raise AssertionError("expected ValueError")


def run_tests() -> int:
    test_build_tickets_rejects_bad_count()
    test_age_bucket_boundaries()
    test_build_ticket_report_requires_tickets()
    test_build_ticket_report_includes_sections()
    test_build_performance_report_includes_limits()
    test_build_performance_report_rejects_invalid_memory()
    print("6 tests passed")
    return 0


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Build a local profiled script report.")
    parser.add_argument("--test", action="store_true", help="run deterministic capstone tests")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    if args.test:
        return run_tests()
    return run_demo()


if __name__ == "__main__":
    raise SystemExit(main())