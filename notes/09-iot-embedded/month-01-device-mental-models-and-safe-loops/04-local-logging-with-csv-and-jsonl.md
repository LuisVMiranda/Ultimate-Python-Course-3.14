# Local Logging with CSV and JSONL

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Choose between CSV and JSON Lines for simple sensor logs.
- Write local log files under a safe project folder.
- Avoid storing private absolute paths in records.
- Keep log-writing functions small and testable.

## 🧠 Layman Explanation

A sensor log is a notebook for device readings. CSV is like a spreadsheet table. JSON Lines is like one small structured note per line. Both are useful when the records are small, local, and easy to inspect.

> Key mental model: log enough to debug the device, not enough to expose the person or machine.

## 🌍 Why This Matters

IoT projects create data quickly. A careless logger can fill storage, leak private paths, or mix invalid and valid readings without context. Beginner projects should write to an obvious local folder and keep records limited to values, units, status, and simple timestamps.

| Format | Good for | Watch out for |
|---|---|---|
| CSV | Spreadsheet review and simple tables | Nested data is awkward |
| JSON Lines | One JSON object per record | Each line must be valid JSON |
| Plain text | Human notes | Harder to parse reliably |

## 📚 Concept Walkthrough

This lesson writes both CSV and JSON Lines. The records use simple dictionaries so they can be serialized with the standard library. The output folder is passed in as a `Path`, which keeps file behavior explicit and testable.

For privacy, avoid writing:

- Full home directory paths.
- Real device serial numbers in public examples.
- Wi-Fi names, tokens, or location labels.
- More precision than the project needs.

## 💻 Code Example

```python
import csv
import json
from pathlib import Path


def safe_output_dir(root: Path, folder_name: str = "sensor-output") -> Path:
    if not folder_name or "/" in folder_name or "\\" in folder_name:
        raise ValueError("folder_name must be a simple local folder name")
    output = root / folder_name
    output.mkdir(parents=True, exist_ok=True)
    return output


def write_csv(path: Path, records: list[dict[str, object]]) -> None:
    if not records:
        raise ValueError("records cannot be empty")
    fieldnames = ["sample", "sensor_id", "kind", "value", "unit", "status"]
    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(records)


def write_jsonl(path: Path, records: list[dict[str, object]]) -> None:
    if not records:
        raise ValueError("records cannot be empty")
    with path.open("w", encoding="utf-8") as file:
        for record in records:
            file.write(json.dumps(record, sort_keys=True) + "\n")


def main() -> None:
    records = [
        {"sample": 1, "sensor_id": "sim-temp-01", "kind": "temperature", "value": 22.4, "unit": "C", "status": "ok"},
        {"sample": 2, "sensor_id": "sim-temp-01", "kind": "temperature", "value": 31.1, "unit": "C", "status": "ok"},
    ]
    output = safe_output_dir(Path("."), "sensor-output")
    write_csv(output / "readings.csv", records)
    write_jsonl(output / "readings.jsonl", records)
    print(f"wrote {len(records)} records to {output.name}")


if __name__ == "__main__":
    main()
```

## ⚠️ Common Mistakes

- Writing logs into random working directories without naming the output folder.
- Putting absolute paths or secrets inside log records.
- Appending forever without size, count, or rotation planning.
- Writing CSV rows with inconsistent columns.
- Catching all file errors and pretending logging succeeded.

## 💡 Reminder

Every field in a log should earn its place.

## 🧼 Clean-Code Lens

- Pass paths into functions instead of hard-coding them deep inside logic.
- Validate output folder names before creating directories.
- Keep CSV field names stable.
- Use UTF-8 explicitly.
- Keep examples local and easy to delete.

## 🧪 Practice Tasks

1. Add a `created_at` field using a simple numeric timestamp.
2. Reject records that do not contain the required CSV keys.
3. Add a maximum record count check before writing.
4. Explain when CSV would be better than JSON Lines for a beginner project.

## ✅ Knowledge Check

1. Why is CSV useful for early sensor logs?
2. What makes JSON Lines different from one large JSON list?
3. Why does the output folder name get validated?
4. Which private details should not appear in public sample logs?
5. Why should log fields stay stable?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  CONSIDER: spreadsheet, simple rows, easy review
END

CHECK 2
BEGIN
  CONSIDER: one JSON object per line, streaming-friendly
END

CHECK 3
BEGIN
  CONSIDER: local folder only, avoid path traversal
END

CHECK 4
BEGIN
  CONSIDER: home path, token, real device id, location
END

CHECK 5
BEGIN
  CONSIDER: parsing, dashboards, tests, future imports
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: csv](https://docs.python.org/3.14/library/csv.html)
- [Official Python 3.14 documentation: json](https://docs.python.org/3.14/library/json.html)
- [Official Python 3.14 documentation: pathlib](https://docs.python.org/3.14/library/pathlib.html)

## 🧭 Takeaways

- CSV and JSON Lines are enough for many beginner sensor logs.
- Local logs should be explicit, small, and privacy-aware.
- Stable fields make logs easier to test, parse, and explain.
