# 05 - Comparing Baselines and Tamper Reports

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Compare a baseline manifest with a current manifest.
- Classify files as unchanged, changed, added, or deleted.
- Use constant-time comparison for digest strings where practical.
- Write a tamper report that avoids overclaiming.
- Test common comparison cases.

## 🧠 Layman Explanation

After you make the first packing list, the next job is comparison. Are all the expected boxes still there? Did any labels change? Did a new box appear?

For files, the report categories are similar: unchanged, changed, added, and deleted.

> Mental model: comparison turns two snapshots into review questions.

## 🌍 Why This Matters

Integrity monitoring is useful only if the report is clear. A vague "something is wrong" message wastes time. A report that says `config/app.json changed` or `scripts/deploy.py deleted` gives a teammate a concrete starting point.

The language should stay careful. A changed file may be a normal release, a mistake, or malicious tampering. The tool should report facts and leave investigation claims to authorized responders.

## 📚 Concept Walkthrough

| Status | Meaning | Useful Follow-Up |
|---|---|---|
| `unchanged` | Path and digest match baseline | Usually no action |
| `changed` | Same path, different digest or size | Review commit, ticket, or owner |
| `added` | Current file was not in baseline | Decide whether it belongs |
| `deleted` | Baseline file is missing now | Restore, approve removal, or investigate |
| `review` | Tool skipped or could not compare | Check scope and error details |

Python's `hmac.compare_digest()` is often used for safer digest comparisons because it avoids simple timing differences. Timing is not the biggest risk in this local tool, but using the habit is valuable.

## 💻 Code Example

```python
from __future__ import annotations

import hmac
import json
import shutil
import unittest
from dataclasses import asdict, dataclass
from pathlib import Path


@dataclass(frozen=True)
class ManifestEntry:
    relative_path: str
    size_bytes: int
    sha256: str


@dataclass(frozen=True)
class IntegrityFinding:
    relative_path: str
    status: str
    message: str


def compare_manifests(
    baseline: list[ManifestEntry],
    current: list[ManifestEntry],
) -> list[IntegrityFinding]:
    baseline_by_path = {entry.relative_path: entry for entry in baseline}
    current_by_path = {entry.relative_path: entry for entry in current}
    findings: list[IntegrityFinding] = []

    for relative_path in sorted(baseline_by_path | current_by_path):
        old = baseline_by_path.get(relative_path)
        new = current_by_path.get(relative_path)
        if old is None and new is not None:
            findings.append(IntegrityFinding(relative_path, "added", "file is new in current snapshot"))
        elif old is not None and new is None:
            findings.append(IntegrityFinding(relative_path, "deleted", "file from baseline is missing"))
        elif old is not None and new is not None:
            same_size = old.size_bytes == new.size_bytes
            same_digest = hmac.compare_digest(old.sha256, new.sha256)
            status = "unchanged" if same_size and same_digest else "changed"
            message = "file matches baseline" if status == "unchanged" else "file differs from baseline"
            findings.append(IntegrityFinding(relative_path, status, message))

    return findings


def write_report(findings: list[IntegrityFinding], destination: Path) -> None:
    payload = {
        "summary": {status: sum(1 for finding in findings if finding.status == status) for status in sorted({f.status for f in findings})},
        "findings": [asdict(finding) for finding in findings],
        "note": "Changed files require authorized human review before conclusions.",
    }
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(json.dumps(payload, indent=2, sort_keys=True), encoding="utf-8")


class ManifestComparisonTests(unittest.TestCase):
    def setUp(self) -> None:
        self.base = Path(".verification-temp/cyber-month02-lesson05")
        if self.base.exists():
            shutil.rmtree(self.base)
        self.base.mkdir(parents=True)

    def test_classifies_changed_added_deleted_and_unchanged(self) -> None:
        baseline = [
            ManifestEntry("app.py", 10, "a" * 64),
            ManifestEntry("config.json", 12, "b" * 64),
            ManifestEntry("old.txt", 3, "c" * 64),
        ]
        current = [
            ManifestEntry("app.py", 10, "a" * 64),
            ManifestEntry("config.json", 13, "d" * 64),
            ManifestEntry("new.txt", 5, "e" * 64),
        ]
        statuses = {finding.relative_path: finding.status for finding in compare_manifests(baseline, current)}
        self.assertEqual(statuses["app.py"], "unchanged")
        self.assertEqual(statuses["config.json"], "changed")
        self.assertEqual(statuses["old.txt"], "deleted")
        self.assertEqual(statuses["new.txt"], "added")

    def test_report_contains_careful_note(self) -> None:
        destination = self.base / "report.json"
        write_report([IntegrityFinding("app.py", "changed", "file differs from baseline")], destination)
        report = json.loads(destination.read_text(encoding="utf-8"))
        self.assertIn("human review", report["note"])


if __name__ == "__main__":
    unittest.main()
```

The report uses careful language: "changed" and "requires review" instead of "attacked."

## ⚠️ Common Mistakes

| Mistake | Why It Hurts | Better Approach |
|---|---|---|
| Reporting only a total count | Reviewers lack action details | Include path, status, and message |
| Calling every difference tampering | Overstates evidence | Use careful factual language |
| Ignoring added files | New files can be important | Compare both path sets |
| Ignoring deleted files | Missing files can break systems | Report baseline files that disappeared |
| Comparing only size | Same size can still mean changed bytes | Compare digest and size |

## 💡 Reminder

The tool reports differences. People with context decide what the differences mean.

## 🧼 Clean-Code Lens

- Index manifests by relative path before comparison.
- Sort paths for stable reports.
- Keep comparison separate from report writing.
- Use statuses that are easy to filter.
- Add tests for each status category.

## 🧪 Practice Tasks

1. Add a `severity` field that marks deleted and changed files as `review`.
2. Add a Markdown report renderer.
3. Add a test for two files with the same size but different digest.
4. Add a summary count for `unchanged` files.
5. Write an operator note explaining what to check after a changed file appears.

## ✅ Knowledge Check

1. What four main statuses does the comparison create?
2. Why should reports avoid saying "attacked" automatically?
3. Why is comparing both baseline and current path sets important?
4. Why is file size alone not enough?
5. What does `compare_digest()` help with?

## 🔑 Answer-Key Pointers

```text
PRACTICE
BEGIN
  CONSIDER: severity, Markdown, same-size different-digest test, summary count, operator note
  WATCH: changed means review, not automatic blame
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: unchanged changed added deleted, careful evidence, both sets, digest needed, safer comparison habit
END
```

## 🔗 Resources

- [Python 3.14 `hmac`](https://docs.python.org/3.14/library/hmac.html)
- [Python 3.14 `json`](https://docs.python.org/3.14/library/json.html)
- [Python 3.14 `dataclasses`](https://docs.python.org/3.14/library/dataclasses.html)
- [Python 3.14 `unittest`](https://docs.python.org/3.14/library/unittest.html)

## 🧭 Takeaways

- Comparison makes integrity evidence useful.
- Added and deleted files matter as much as changed files.
- Good reports are factual, scoped, and reviewable.
- Digest comparison is stronger than size comparison.
- Tests should cover every status category.

