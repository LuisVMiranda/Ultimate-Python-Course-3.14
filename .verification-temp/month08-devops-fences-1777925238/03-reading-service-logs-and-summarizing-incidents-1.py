from dataclasses import dataclass
from pathlib import Path
import json
import shutil
import unittest


@dataclass(frozen=True)
class ParsedLog:
    level: str
    operation: str
    duration_ms: int
    message: str


@dataclass(frozen=True)
class LogSummary:
    total_events: int
    error_events: int
    slow_events: int
    malformed_lines: tuple[int, ...]
    errors_by_operation: dict[str, int]


def reset_folder(path: Path) -> None:
    if path.exists():
        shutil.rmtree(path)
    path.mkdir(parents=True)


def parse_log_line(line: str) -> ParsedLog:
    payload = json.loads(line)
    return ParsedLog(
        level=str(payload["level"]).upper(),
        operation=str(payload["operation"]),
        duration_ms=int(payload.get("duration_ms", 0)),
        message=str(payload.get("message", "")),
    )


def summarize_log_file(path: Path, slow_threshold_ms: int = 500) -> LogSummary:
    total = 0
    errors = 0
    slow = 0
    malformed: list[int] = []
    by_operation: dict[str, int] = {}
    with path.open("r", encoding="utf-8") as log_file:
        for line_number, line in enumerate(log_file, start=1):
            if not line.strip():
                continue
            try:
                event = parse_log_line(line)
            except (json.JSONDecodeError, KeyError, TypeError, ValueError):
                malformed.append(line_number)
                continue
            total += 1
            if event.level in {"ERROR", "CRITICAL"}:
                errors += 1
                by_operation[event.operation] = by_operation.get(event.operation, 0) + 1
            if event.duration_ms >= slow_threshold_ms:
                slow += 1
    return LogSummary(total, errors, slow, tuple(malformed), dict(sorted(by_operation.items())))


def format_incident_summary(summary: LogSummary) -> str:
    lines = [
        f"events scanned: {summary.total_events}",
        f"error events: {summary.error_events}",
        f"slow events: {summary.slow_events}",
        f"malformed lines: {list(summary.malformed_lines)}",
    ]
    for operation, count in summary.errors_by_operation.items():
        lines.append(f"errors for {operation}: {count}")
    return "\n".join(lines)


class ServiceLogSummaryTests(unittest.TestCase):
    def test_summarizer_counts_errors_slow_events_and_bad_lines(self) -> None:
        root = Path(".verification-temp") / "service-log-summary"
        reset_folder(root)
        log_path = root / "service.jsonl"
        rows = [
            {"level": "INFO", "operation": "checkout", "duration_ms": 120, "message": "ok"},
            {"level": "ERROR", "operation": "checkout", "duration_ms": 650, "message": "gateway timeout"},
            "not json",
            {"level": "CRITICAL", "operation": "billing", "duration_ms": 900, "message": "dependency down"},
        ]
        with log_path.open("w", encoding="utf-8") as log_file:
            for row in rows:
                if isinstance(row, str):
                    log_file.write(row + "\n")
                else:
                    log_file.write(json.dumps(row) + "\n")
        summary = summarize_log_file(log_path)
        self.assertEqual(summary.total_events, 3)
        self.assertEqual(summary.error_events, 2)
        self.assertEqual(summary.slow_events, 2)
        self.assertEqual(summary.malformed_lines, (3,))
        self.assertIn("errors for checkout: 1", format_incident_summary(summary))


if __name__ == "__main__":
    unittest.main()
