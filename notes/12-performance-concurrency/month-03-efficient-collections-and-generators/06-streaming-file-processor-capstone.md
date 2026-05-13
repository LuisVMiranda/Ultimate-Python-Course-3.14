# 06 - Streaming File Processor Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Build a local streaming CSV processor.
- Combine efficient collections with generator pipelines.
- Write a privacy-safe summary report.
- Include deterministic tests for file and validation behavior.

## 🧠 Layman Explanation

This capstone is a small data-processing tool. It reads fictional support events from a CSV file, validates each row, counts useful information, and writes a report. It avoids loading the whole CSV into memory, and it keeps all generated files inside a local workspace.

> Mental model: a streaming processor should read carefully, summarize safely, and prove its behavior with tests.

## 🌍 Why This Matters

Many professional Python jobs include file processors: importers, report builders, validation tools, log analyzers, and migration helpers. These tools are often simple enough to write in a day but important enough to break a workflow if they mishandle memory, paths, malformed rows, or private data.

This capstone models a lightweight but professional pattern: local fixtures, explicit boundaries, small functions, deterministic tests, and honest reporting.

## 📚 Concept Walkthrough

| Capstone Piece | Responsibility | Professional Habit |
|---|---|---|
| `ensure_inside_workspace()` | Keep paths contained | Avoid accidental outside reads/writes |
| `iter_support_events()` | Stream and validate CSV rows | Avoid loading the whole file |
| `summarize_events()` | Count statuses and owners | Use efficient collections clearly |
| `build_report()` | Produce human-readable evidence | Avoid raw private data |
| `--test` mode | Verify behavior | Keep examples runnable |

## 💻 Complete Capstone

Save this as `streaming_file_processor_capstone.py`. Run the demo with `python streaming_file_processor_capstone.py`. Run tests with `python streaming_file_processor_capstone.py --test`.

```python
from __future__ import annotations

import argparse
import csv
from collections import Counter
from collections.abc import Iterable, Iterator
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class SupportEvent:
    event_id: str
    owner: str
    status: str
    minutes_open: int


@dataclass(frozen=True)
class StreamSummary:
    row_count: int
    skipped_rows: int
    status_counts: dict[str, int]
    owner_counts: dict[str, int]
    stale_event_ids: list[str]


def ensure_inside_workspace(path: Path, workspace: Path) -> Path:
    resolved_workspace = workspace.resolve()
    resolved_path = path.resolve()
    if resolved_path != resolved_workspace and resolved_workspace not in resolved_path.parents:
        raise ValueError("path must stay inside the workspace")
    return resolved_path


def normalize_label(value: str, field_name: str) -> str:
    cleaned = value.strip().lower().replace(" ", "-")
    if not cleaned:
        raise ValueError(f"{field_name} must not be blank")
    return cleaned


def parse_minutes(value: str) -> int:
    try:
        minutes = int(value)
    except ValueError as exc:
        raise ValueError("minutes_open must be an integer") from exc
    if minutes < 0:
        raise ValueError("minutes_open must not be negative")
    return minutes


def parse_event(row: dict[str, str]) -> SupportEvent:
    return SupportEvent(
        event_id=normalize_label(row.get("event_id", ""), "event_id").upper(),
        owner=normalize_label(row.get("owner", ""), "owner"),
        status=normalize_label(row.get("status", ""), "status"),
        minutes_open=parse_minutes(row.get("minutes_open", "")),
    )


def iter_support_events(path: Path) -> Iterator[SupportEvent | None]:
    with path.open("r", encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file)
        required = {"event_id", "owner", "status", "minutes_open"}
        if not reader.fieldnames or not required.issubset(reader.fieldnames):
            raise ValueError("CSV is missing required columns")
        for row in reader:
            try:
                yield parse_event(row)
            except ValueError:
                yield None


def summarize_events(events: Iterable[SupportEvent | None]) -> StreamSummary:
    status_counts: Counter[str] = Counter()
    owner_counts: Counter[str] = Counter()
    stale_event_ids: list[str] = []
    row_count = 0
    skipped_rows = 0

    for event in events:
        row_count += 1
        if event is None:
            skipped_rows += 1
            continue
        status_counts[event.status] += 1
        owner_counts[event.owner] += 1
        if event.minutes_open >= 240 and event.status != "resolved":
            stale_event_ids.append(event.event_id)

    return StreamSummary(
        row_count=row_count,
        skipped_rows=skipped_rows,
        status_counts=dict(status_counts),
        owner_counts=dict(owner_counts),
        stale_event_ids=stale_event_ids,
    )


def build_report(summary: StreamSummary) -> str:
    lines = [
        "Streaming Support Event Report",
        "==============================",
        f"Rows reviewed: {summary.row_count}",
        f"Rows skipped: {summary.skipped_rows}",
        "Status counts:",
    ]
    for status, count in sorted(summary.status_counts.items()):
        lines.append(f"- {status}: {count}")
    lines.append("Top owners:")
    for owner, count in sorted(summary.owner_counts.items(), key=lambda item: (-item[1], item[0]))[:3]:
        lines.append(f"- {owner}: {count}")
    lines.append("Stale unresolved event IDs:")
    lines.extend(f"- {event_id}" for event_id in summary.stale_event_ids[:5])
    if not summary.stale_event_ids:
        lines.append("- none")
    lines.append("Privacy note: report contains summary counts and fictional event IDs only.")
    return "\n".join(lines)


def write_demo_input(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        "\n".join(
            [
                "event_id,owner,status,minutes_open",
                "evt-001,Ari,open,15",
                "evt-002,Bea,waiting,300",
                "evt-003,Ari,resolved,420",
                "evt-004,Cy,open,250",
                "evt-005,,open,20",
            ]
        )
        + "\n",
        encoding="utf-8",
    )


def process_file(input_path: Path, output_path: Path, workspace: Path) -> StreamSummary:
    safe_input = ensure_inside_workspace(input_path, workspace)
    safe_output = ensure_inside_workspace(output_path, workspace)
    safe_output.parent.mkdir(parents=True, exist_ok=True)
    summary = summarize_events(iter_support_events(safe_input))
    safe_output.write_text(build_report(summary), encoding="utf-8")
    return summary


def run_demo() -> int:
    workspace = Path("generated/month03-streaming-capstone")
    input_path = workspace / "events.csv"
    output_path = workspace / "report.txt"
    write_demo_input(input_path)
    summary = process_file(input_path, output_path, workspace)
    print(build_report(summary))
    print(f"\nReport written to {output_path}")
    return 0


def test_parse_event_normalizes_values() -> None:
    event = parse_event({"event_id": " evt-1 ", "owner": "Ari Lee", "status": "Open", "minutes_open": "5"})
    assert event.event_id == "EVT-1"
    assert event.owner == "ari-lee"
    assert event.status == "open"
    assert event.minutes_open == 5


def test_parse_minutes_rejects_negative_values() -> None:
    try:
        parse_minutes("-1")
    except ValueError as exc:
        assert "negative" in str(exc)
    else:
        raise AssertionError("expected ValueError")


def test_summarize_events_counts_and_skips() -> None:
    events: list[SupportEvent | None] = [
        SupportEvent("EVT-1", "ari", "open", 10),
        None,
        SupportEvent("EVT-2", "ari", "waiting", 300),
    ]
    summary = summarize_events(events)
    assert summary.row_count == 3
    assert summary.skipped_rows == 1
    assert summary.status_counts["open"] == 1
    assert summary.owner_counts["ari"] == 2
    assert summary.stale_event_ids == ["EVT-2"]


def test_build_report_avoids_raw_rows() -> None:
    summary = StreamSummary(
        row_count=2,
        skipped_rows=0,
        status_counts={"open": 2},
        owner_counts={"ari": 2},
        stale_event_ids=[],
    )
    report = build_report(summary)
    assert "Privacy note" in report
    assert "none" in report


def test_workspace_boundary_rejects_outside_path() -> None:
    workspace = Path("generated/month03-tests")
    try:
        ensure_inside_workspace(Path("..") / "outside.csv", workspace)
    except ValueError as exc:
        assert "workspace" in str(exc)
    else:
        raise AssertionError("expected ValueError")


def test_process_file_writes_report() -> None:
    workspace = Path("generated/month03-tests")
    input_path = workspace / "events.csv"
    output_path = workspace / "report.txt"
    write_demo_input(input_path)
    summary = process_file(input_path, output_path, workspace)
    assert summary.row_count == 5
    assert summary.skipped_rows == 1
    assert output_path.exists()
    assert "Rows reviewed: 5" in output_path.read_text(encoding="utf-8")


def run_tests() -> int:
    test_parse_event_normalizes_values()
    test_parse_minutes_rejects_negative_values()
    test_summarize_events_counts_and_skips()
    test_build_report_avoids_raw_rows()
    test_workspace_boundary_rejects_outside_path()
    test_process_file_writes_report()
    print("6 tests passed")
    return 0


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Process fictional support events as a stream.")
    parser.add_argument("--test", action="store_true", help="run deterministic capstone tests")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    if args.test:
        return run_tests()
    return run_demo()


if __name__ == "__main__":
    raise SystemExit(main())
```

## ⚠️ Common Mistakes

| Mistake | Risk | Better Habit |
|---|---|---|
| Loading the full CSV into a list | Memory grows with file size | Stream rows through a generator |
| Writing reports outside the workspace | Accidental data exposure | Resolve and check paths |
| Treating skipped rows as invisible | Hidden data quality problem | Count skipped rows |
| Reporting raw support text | Privacy risk | Report summaries and fictional IDs |

## 💡 Reminder

A good file processor is boring in the best way: predictable paths, bounded memory habits, visible validation, and repeatable tests.

## 🧼 Clean-Code Lens

- Keep parsing, summarizing, reporting, and file writing in separate functions.
- Use `Counter` for counting and plain dictionaries at output boundaries.
- Treat malformed rows as a deliberate policy choice.
- Keep generated data inside local project folders.
- Add tests before changing performance-sensitive logic.

## 🧪 Practice Tasks

1. Add a `priority` column and count high-priority stale events.
2. Change the stale threshold from 240 minutes to a function argument.
3. Add a test for missing CSV headers.
4. Write a short report note explaining why skipped rows are counted.

## ✅ Knowledge Check

1. Why does the capstone stream events instead of loading all rows?
2. What does `Counter` help communicate?
3. Why does the script check workspace boundaries for both input and output?
4. Why are malformed rows counted instead of ignored silently?
5. What makes the `--test` mode useful for future refactoring?

## 🔑 Answer-Key Pointers

```text
PRACTICE
BEGIN
  CONSIDER: priority field, threshold parameter, header validation, data quality note
  WATCH: preserve path containment and fictional local data
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: bounded memory, counting intent, accidental outside access, visible quality signal, regression safety
END
```

## 🔗 Resources

- [Python 3.14 Standard Library: `csv`](https://docs.python.org/3.14/library/csv.html)
- [Python 3.14 Standard Library: `pathlib`](https://docs.python.org/3.14/library/pathlib.html)
- [Python 3.14 Standard Library: `collections.Counter`](https://docs.python.org/3.14/library/collections.html#collections.Counter)
- [Python 3.14 Standard Library: `argparse`](https://docs.python.org/3.14/library/argparse.html)

## 🧭 Takeaways

- Streaming file processors keep memory growth predictable.
- Efficient collections should make intent clearer.
- Path boundaries are part of safe local automation.
- Privacy-safe reports summarize instead of dumping raw rows.
- Tests make performance-focused refactors less risky.

