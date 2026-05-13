# 05 - compression.zstd and Efficient Archives

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain what Zstandard compression is used for.
- Use `compression.zstd.open()` to write and read text report archives.
- Decide when compression is helpful and when it is unnecessary.
- Handle missing optional compression support clearly.
- Avoid hiding sensitive or oversized data in compressed files.

## 🧠 Layman Explanation

Compression is like folding a large report so it takes less space in a folder. The information is still there, but it is packed more efficiently. Zstandard, often called zstd, is a modern compression format designed to be fast while still shrinking data well.

Python 3.14 adds `compression.zstd` to the standard library. That means many programs can write `.zst` files without adding a third-party dependency, as long as the Python build includes the optional module.

> Mental model: compression saves space and transfer time, but it does not make data less sensitive.

## 🌍 Why This Matters

Professional tools often generate outputs that need to be archived:

- Daily status reports.
- JSONL audit exports.
- CSV summaries.
- Log extracts.
- Data-quality reports.

Compression can reduce storage and speed up transfers. It also adds responsibilities: error handling, format documentation, compatibility notes, and privacy review. A compressed file can still contain private customer names, tokens, account IDs, or operational details.

## 📚 Concept Walkthrough

| Idea | Meaning | Practical Use |
|---|---|---|
| Zstandard | Fast lossless compression algorithm | Report archives and data exports |
| `.zst` | Common file extension for zstd-compressed files | Naming compressed report output |
| Text mode | Compress/decompress strings with encoding | JSONL and CSV-style archives |
| Binary mode | Compress/decompress bytes | Images, binary payloads, exact byte streams |
| Compression level | Tradeoff between speed and size | Use conservative defaults for CLI tools |
| Optional module | May be missing from some CPython builds | Provide clear fallback or message |

## 💻 Writing a Compressed Text Archive

```python
from collections.abc import Iterable
import json
from pathlib import Path
import compression.zstd as zstd


def write_jsonl_zst(path: Path, rows: Iterable[dict[str, object]]) -> None:
    if path.suffix != ".zst":
        raise ValueError("Compressed archive path must end with .zst")

    with zstd.open(path, "wt", encoding="utf-8", level=3) as archive:
        for row in rows:
            archive.write(json.dumps(row, sort_keys=True))
            archive.write("\n")
```

The function writes one JSON object per line. That is useful for report archives because each row can be processed independently after decompression.

## 💻 Reading a Compressed Text Archive

```python
def read_jsonl_zst(path: Path) -> list[dict[str, object]]:
    rows: list[dict[str, object]] = []

    with zstd.open(path, "rt", encoding="utf-8") as archive:
        for line_number, line in enumerate(archive, start=1):
            stripped = line.strip()
            if not stripped:
                continue
            try:
                value = json.loads(stripped)
            except json.JSONDecodeError as error:
                raise ValueError(f"Invalid JSON on line {line_number}") from error

            if not isinstance(value, dict):
                raise ValueError(f"Line {line_number} must contain a JSON object")

            rows.append(value)

    return rows
```

Reading compressed data needs validation just like reading plain data. Compression changes the storage format, not the trust level.

## 💻 Optional Support Check

Some Python builds may not include the optional module. Keep the check isolated:

```python
from importlib.util import find_spec


def has_zstd_support() -> bool:
    return find_spec("compression.zstd") is not None


def require_zstd_support() -> None:
    if not has_zstd_support():
        raise RuntimeError(
            "compression.zstd is unavailable in this Python build; "
            "write the plain report instead."
        )
```

For the capstone, the plain report is required and the compressed archive can be optional. That keeps the main workflow useful even when archive support is unavailable.

## 🔐 Archive Safety Rules

| Risk | Safer Habit |
|---|---|
| Compressed file contains private data | Review fields before writing |
| Huge input expands unexpectedly | Limit input size and row count |
| Corrupt archive crashes command | Catch decompression and JSON errors clearly |
| Missing module breaks basic reporting | Make compression optional if business rules allow |
| Ambiguous file extension | Use clear `.jsonl.zst` or `.html.zst` naming |
| Compression hides bad records | Validate before archiving |

## ⚠️ Common Mistakes

- Treating compression as encryption.
- Compressing raw logs without removing secrets.
- Writing archives before validating report data.
- Using a high compression level by default without measuring.
- Letting optional compression failure delete the plain report.
- Forgetting to document how users can read the archive.

## 💡 Reminder

Compressed private data is still private data.

## 🧼 Clean-Code Lens

- Keep compression functions separate from rendering functions.
- Use explicit file extensions.
- Prefer moderate compression defaults before measuring.
- Validate data before compression.
- Make optional compression failure visible but not destructive.
- Test corrupt, empty, and non-object JSONL archive cases.

## 🧪 Practice Tasks

1. Add a row-count limit to `read_jsonl_zst()`.
2. Write a function that creates an archive path by changing `report.html` to `report.html.zst`.
3. Add tests for an invalid suffix and invalid JSON line.
4. Decide whether `safereport` should compress HTML, JSONL metadata, or both.
5. Write a user-facing warning explaining that compression is not encryption.

## ✅ Knowledge Check

1. What does Zstandard compression help with?
2. Why is `compression.zstd` described as optional?
3. Why should report data be validated before compression?
4. What is the difference between compression and encryption?
5. Why should archive file names use clear extensions?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: counter, maximum rows, ValueError, resource safety
END

TASK 2
BEGIN
  CONSIDER: Path.with_name, original suffixes, .zst ending
END

TASK 3
BEGIN
  CONSIDER: invalid suffix, JSONDecodeError wrapped as ValueError
END

TASK 4
BEGIN
  CONSIDER: user need, privacy review, compatibility, file size
END

TASK 5
BEGIN
  CONSIDER: smaller file, same sensitive content, access controls
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: storage size, transfer speed, optional CPython module, validation, not encryption, clear naming
END
```

## 🔗 Resources

- [Python 3.14 `compression.zstd` documentation](https://docs.python.org/3.14/library/compression.zstd.html)
- [Python 3.14 compression package documentation](https://docs.python.org/3.14/library/compression.html)
- [Python 3.14 `json` documentation](https://docs.python.org/3.14/library/json.html)
- [Python 3.14 `importlib.util` documentation](https://docs.python.org/3.14/library/importlib.html#importlib.util.find_spec)

## 🧭 Takeaways

- `compression.zstd` brings Zstandard support into Python 3.14's standard library.
- Compression can be useful for reports, logs, and archives.
- Compression is not encryption or privacy protection.
- Optional module availability needs a clear policy.
- Archive writing should come after validation and safe output generation.

