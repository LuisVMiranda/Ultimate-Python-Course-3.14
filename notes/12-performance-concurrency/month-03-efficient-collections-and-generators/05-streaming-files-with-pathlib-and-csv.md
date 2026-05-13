# 05 - Streaming Files with `pathlib` and `csv`

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Read CSV rows one at a time with `csv.DictReader`.
- Use `pathlib.Path` for clear local file paths.
- Validate file boundaries before reading or writing.
- Explain why streaming files reduces memory pressure.

## 🧠 Layman Explanation

Reading a whole file into a list is like carrying every box from a warehouse before checking what is inside. Streaming is like opening one box, checking it, and moving to the next. You still process every row, but you do not need to hold every row at the same time.

> Mental model: streaming file code should keep one row in hand and one safety boundary around the workspace.

## 🌍 Why This Matters

CSV files are common in support teams, finance exports, analytics handoffs, test fixtures, and operations reports. A professional script should avoid surprise writes outside the project folder, should not print private raw rows, and should handle malformed input deliberately.

## 📚 Concept Walkthrough

| Concern | Tool or Habit | Reason |
|---|---|---|
| Clear paths | `pathlib.Path` | Avoid fragile string path building |
| CSV parsing | `csv.DictReader` | Read named columns row by row |
| Workspace boundary | `Path.resolve()` comparison | Prevent accidental outside writes |
| Output report | Small summary file | Avoid dumping raw private data |

## 💻 Code Example

This example writes a tiny local fixture, streams it back, and summarizes valid rows.

```python
from __future__ import annotations

import csv
from collections.abc import Iterator
from pathlib import Path


def ensure_inside_workspace(path: Path, workspace: Path) -> Path:
    resolved_workspace = workspace.resolve()
    resolved_path = path.resolve()
    if resolved_path != resolved_workspace and resolved_workspace not in resolved_path.parents:
        raise ValueError("path must stay inside the workspace")
    return resolved_path


def iter_csv_events(path: Path) -> Iterator[dict[str, str]]:
    with path.open("r", encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file)
        required = {"event_id", "status"}
        if not reader.fieldnames or not required.issubset(reader.fieldnames):
            raise ValueError("CSV must include event_id and status columns")
        for row in reader:
            event_id = (row.get("event_id") or "").strip()
            status = (row.get("status") or "").strip().lower()
            if event_id and status:
                yield {"event_id": event_id, "status": status}


def summarize_csv(path: Path, workspace: Path) -> dict[str, int]:
    safe_path = ensure_inside_workspace(path, workspace)
    counts: dict[str, int] = {}
    for event in iter_csv_events(safe_path):
        status = event["status"]
        counts[status] = counts.get(status, 0) + 1
    return counts


def main() -> None:
    workspace = Path("generated/month03-file-demo")
    workspace.mkdir(parents=True, exist_ok=True)
    csv_path = workspace / "events.csv"
    csv_path.write_text(
        "event_id,status\nEVT-1,open\nEVT-2,waiting\nEVT-3,open\n",
        encoding="utf-8",
    )
    print(summarize_csv(csv_path, workspace))


if __name__ == "__main__":
    main()
```

## ⚠️ Common Mistakes

| Mistake | Risk | Better Habit |
|---|---|---|
| Reading with `file.read().splitlines()` | Loads whole file and mishandles CSV quoting | Use `csv.DictReader` |
| Writing beside real user files | Accidental data loss | Keep generated files in a project folder |
| Printing raw CSV rows in reports | Privacy exposure | Report counts and decisions |
| Trusting headers blindly | Confusing errors later | Validate required columns first |

## 💡 Reminder

File performance and file safety belong together. A fast script that writes to the wrong place is not a good script.

## 🧼 Clean-Code Lens

- Pass paths into functions instead of hard-coding user folders.
- Resolve paths before enforcing workspace boundaries.
- Validate headers before processing rows.
- Keep generated examples in a predictable local folder.
- Report summaries instead of raw sensitive records.

## 🧪 Practice Tasks

1. Add a `priority` column and count only high-priority open events.
2. Add a second invalid blank row and confirm it is skipped.
3. Write a report file with only summary counts.
4. Explain why `newline=""` appears when opening CSV files.

## ✅ Knowledge Check

1. Why does `csv.DictReader` help with named columns?
2. Why should the example validate required headers?
3. What does the workspace boundary check protect?
4. Why is streaming better than reading every row into a list for large files?
5. Why should reports avoid raw private rows?

## 🔑 Answer-Key Pointers

```text
PRACTICE
BEGIN
  CONSIDER: priority filter, blank validation, summary output, csv newline handling
  WATCH: keep generated files inside the workspace
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: field names, early error, path containment, bounded memory, privacy
END
```

## 🔗 Resources

- [Python 3.14 Standard Library: `csv`](https://docs.python.org/3.14/library/csv.html)
- [Python 3.14 Standard Library: `pathlib`](https://docs.python.org/3.14/library/pathlib.html)
- [Python 3.14 Tutorial: Reading and Writing Files](https://docs.python.org/3.14/tutorial/inputoutput.html#reading-and-writing-files)

## 🧭 Takeaways

- Stream CSV rows with `csv.DictReader`.
- Use `Path` objects for readable file handling.
- Validate headers before processing rows.
- Keep generated data inside a known workspace.
- Summaries are safer than raw-row reports.
