# 04 - JSON Manifests and Run Metadata

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why automation tools write run metadata.
- Create a JSON manifest with counts, warnings, and source information.
- Serialize structured data with `json.dumps`.
- Avoid unsafe JSON parsing habits.
- Keep report evidence machine-readable.

## 🧠 Layman Explanation

A manifest is a receipt for a script run. It says what file was processed, how many rows were accepted, how many were rejected, when the run happened, and what warnings need review.

The cleaned CSV is for another spreadsheet or data tool. The JSON manifest is for automation, audits, and repeatable checks.

> Key mental model: a manifest is the script's receipt, not the script's diary.

## 🌍 Why This Matters

In real operations, someone may ask: "Which file did this report come from?" or "Why are there fewer rows in the cleaned output than in the original export?" A JSON manifest gives a stable answer that another program can inspect later.

JSON is also safer for structured data exchange than inventing a custom text format, but untrusted JSON still needs size limits and validation.

## 📚 Concept Walkthrough

| Manifest Field | Why It Helps |
|---|---|
| `source_name` | Identifies the input without exposing full local paths |
| `accepted_rows` | Shows how many rows passed validation |
| `rejected_rows` | Shows how much cleanup needs review |
| `warnings` | Lists non-fatal issues |
| `schema_version` | Lets future scripts handle report changes |

## 💻 Code Example

```python
from __future__ import annotations

import json
import unittest
from dataclasses import asdict, dataclass
from datetime import UTC, datetime


@dataclass(frozen=True)
class CleanupManifest:
    schema_version: str
    source_name: str
    generated_at: str
    accepted_rows: int
    rejected_rows: int
    warnings: list[str]


def build_manifest(source_name: str, accepted: int, rejected: int, warnings: list[str]) -> CleanupManifest:
    return CleanupManifest(
        schema_version="csv-cleanup-report-v1",
        source_name=source_name,
        generated_at=datetime.now(UTC).isoformat(timespec="seconds"),
        accepted_rows=accepted,
        rejected_rows=rejected,
        warnings=list(warnings),
    )


def manifest_to_json(manifest: CleanupManifest) -> str:
    return json.dumps(asdict(manifest), indent=2, sort_keys=True)


def manifest_from_json(text: str, *, max_characters: int = 20_000) -> dict[str, object]:
    if len(text) > max_characters:
        raise ValueError("Manifest is too large to parse safely.")
    loaded = json.loads(text)
    if not isinstance(loaded, dict):
        raise ValueError("Manifest must be a JSON object.")
    return loaded


class ManifestTests(unittest.TestCase):
    def test_manifest_json_contains_counts(self) -> None:
        manifest = build_manifest("customers.csv", 10, 2, ["2 rows rejected"])
        text = manifest_to_json(manifest)
        loaded = manifest_from_json(text)
        self.assertEqual(10, loaded["accepted_rows"])
        self.assertEqual("customers.csv", loaded["source_name"])

    def test_large_json_is_rejected_before_parsing(self) -> None:
        with self.assertRaisesRegex(ValueError, "too large"):
            manifest_from_json(" " * 20_001)


if __name__ == "__main__":
    unittest.main()
```

The `source_name` field intentionally stores the file name, not the user's full absolute path. Full local paths can leak usernames, client names, folder structures, and project names.

## ⚠️ Common Mistakes

- Storing a full private file path in a report that may be shared.
- Writing a plain text summary when a future script needs structured values.
- Parsing untrusted JSON without a size limit.
- Forgetting `schema_version`, then breaking older reports later.
- Storing raw rejected row values in public manifests.

## 💡 Reminder

Write enough metadata to explain the run, but not so much that the report becomes a privacy leak.

## 🧼 Clean-Code Lens

- Use a data class for manifest shape.
- Sort JSON keys for stable diffs.
- Include a schema version.
- Bound the size of JSON you parse.
- Store warnings as a list, not as one long string.

## 🧪 Practice Tasks

1. Add an `output_files` list to the manifest.
2. Add a `source_hash` field for advanced integrity checking.
3. Add a test that rejects JSON arrays as manifests.
4. Add a warning when rejected rows are greater than zero.

## ✅ Knowledge Check

1. Why is JSON useful for automation evidence?
2. Why should a manifest include a schema version?
3. Why can full local paths be sensitive?
4. Why should untrusted JSON have a size limit?
5. What belongs in warnings instead of raw rejected rows?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: machine-readable evidence, future compatibility, path privacy, CPU memory risk, summarized review cues
END

PRACTICE
BEGIN
  EXTEND: output_files, source_hash, object-only parse, rejected-count warning
  WATCH: no raw private rows in public JSON
END
```

## 🔗 Resources

- [Python 3.14 `json` documentation](https://docs.python.org/3.14/library/json.html)
- [Python 3.14 `datetime` documentation](https://docs.python.org/3.14/library/datetime.html)
- [Python 3.14 `dataclasses` documentation](https://docs.python.org/3.14/library/dataclasses.html)

## 🧭 Takeaways

- JSON manifests make script runs reviewable.
- Metadata should be useful and privacy-aware.
- Schema versions protect future compatibility.
- Size limits matter for untrusted JSON.
- Structured evidence is better than vague console output.

