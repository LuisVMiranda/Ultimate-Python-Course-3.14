# Report Artifacts Metadata And Rerun Checks

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain the difference between a report artifact and report metadata.
- Create a small input fingerprint with `hashlib`.
- Write Markdown and JSON outputs from the same analysis run.
- Add warnings that help reviewers judge report quality.
- Compare rerun evidence instead of trusting memory.

## 🧠 Layman Explanation

The report is the thing people read. Metadata is the receipt. It says what input was used, when the report was created, what settings were applied, and whether any warnings were raised.

If two people have the same receipt and same recipe, they can investigate why a report changed.

> Key mental model: metadata is the audit trail beside the report.

## 🌍 Why This Matters

Teams need to know whether a report changed because the data changed, the code changed, the configuration changed, or someone made a manual edit. Metadata cannot answer every question, but it gives a professional starting point.

For public or portfolio work, metadata also helps show discipline without exposing raw rows.

## 📚 Concept Walkthrough

| Artifact | Example | Purpose |
|---|---|---|
| Human report | `support-report.md` | Communicate results |
| Machine metadata | `support-report.metadata.json` | Record evidence |
| Input fingerprint | SHA-256 hash | Detect changed source files |
| Warning list | Low count, missing segment, unusual rate | Prevent overconfidence |
| Rerun comparison | Old metadata versus new metadata | Investigate drift |

Fingerprints are not magic security. They are a practical way to detect whether a file's bytes changed.

## 💻 Code Example

```python
from __future__ import annotations

import hashlib
import json
from datetime import UTC, datetime
from pathlib import Path


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as file:
        for chunk in iter(lambda: file.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def build_metadata(
    input_path: Path,
    output_path: Path,
    row_count: int,
    warnings: list[str],
) -> dict[str, object]:
    return {
        "created_at_utc": datetime.now(UTC).isoformat(timespec="seconds"),
        "input_name": input_path.name,
        "input_sha256": file_sha256(input_path),
        "output_name": output_path.name,
        "row_count": row_count,
        "warnings": warnings,
    }


def write_metadata(metadata: dict[str, object], metadata_path: Path) -> None:
    metadata_path.parent.mkdir(parents=True, exist_ok=True)
    metadata_path.write_text(
        json.dumps(metadata, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )


def compare_input_fingerprint(old: dict[str, object], new: dict[str, object]) -> str:
    if old.get("input_sha256") == new.get("input_sha256"):
        return "Input fingerprint matches previous run."
    return "Input fingerprint changed; review source data before comparing results."
```

The metadata records file names and hashes, not raw rows. That makes it useful for review while staying safer for public sharing.

## ⚠️ Common Mistakes

- Saving only a screenshot of the result.
- Recording the full private input path in public metadata.
- Treating a hash as proof that the data is correct.
- Ignoring warning lists because the report generated successfully.
- Comparing numbers from two reports without checking whether the input changed.

## 💡 Reminder

A report without metadata can be read. A report with metadata can be investigated.

## 🧼 Clean-Code Lens

- Write report and metadata in the same run.
- Store input fingerprints, not raw private data.
- Keep warning messages specific and actionable.
- Use JSON for machine-readable evidence.
- Make rerun checks compare facts, not memory.

## 🧪 Practice Tasks

1. Add the Python version to metadata.
2. Add the report configuration to metadata.
3. Add a warning when `row_count` is zero.
4. Write a function that compares warning lists between two runs.
5. Add a test that changes an input file and confirms the fingerprint changes.

## ✅ Knowledge Check

1. What is the difference between a report artifact and metadata?
2. What does an input fingerprint help detect?
3. Why should public metadata avoid full private paths?
4. Why is a successful run not always a trustworthy report?
5. What should a rerun comparison check before comparing conclusions?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: human output, machine receipt, changed bytes, privacy, warnings, input drift
  WATCH: hash is not correctness proof
END

PRACTICE
BEGIN
  ADD: Python version, config, zero-row warning, warning diff, changed-file test
  KEEP: metadata public-safe
END
```

## 🔗 Resources

- [Python 3.14 `hashlib` documentation](https://docs.python.org/3.14/library/hashlib.html)
- [Python 3.14 `json` documentation](https://docs.python.org/3.14/library/json.html)
- [Python 3.14 `datetime` documentation](https://docs.python.org/3.14/library/datetime.html)
- [pandas IO tools documentation](https://pandas.pydata.org/pandas-docs/stable/user_guide/io.html)

## 🧭 Takeaways

- Metadata gives reviewers evidence about how a report was produced.
- Input fingerprints help detect data changes between runs.
- Warnings and rerun checks are part of report quality, not decoration.
