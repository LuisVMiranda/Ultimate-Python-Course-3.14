# Collecting Bounded Evidence From Local Fixtures

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Collect incident evidence from a known local folder.
- Enforce file allowlists and maximum file sizes.
- Avoid path traversal and arbitrary reads.
- Write tests that prove unsafe inputs are blocked.

## 🧠 Layman Explanation

Evidence collection is like packing a small emergency folder for a doctor. You bring the useful records, not every paper in the house. You also avoid grabbing private documents that do not belong to the problem.

In Python, this means the script should read only expected files from an expected folder and stop when files are too large, missing, or outside the approved boundary.

> Key mental model: an incident collector should have a shopping list, not a blank check.

## 🌍 Why This Matters

Real incident folders may contain logs, config summaries, health-check outputs, deployment notes, and screenshots. They may also contain secrets or large files. A professional collector limits what it reads so it stays fast, reviewable, and safer to run under pressure.

This lesson uses local fixtures instead of production paths. That makes the behavior testable and keeps the learner away from live systems.

## 📚 Concept Walkthrough

| Boundary | Why It Exists | Example Rule |
|---|---|---|
| Base folder | Prevent arbitrary reads | Resolve every file under one incident directory |
| File allowlist | Avoid collecting unrelated data | Read only `service.log`, `health.json`, `deployments.json` |
| Size limit | Keep scripts responsive | Skip files larger than 64 KiB |
| Text decoding | Avoid binary surprises | Read UTF-8 text only |
| Missing files | Keep output honest | Record skipped files instead of crashing silently |

## 💻 Code Example

```python
from __future__ import annotations

import unittest
from dataclasses import dataclass
from pathlib import Path


ALLOWED_FILES = {"service.log", "health.json", "deployments.json"}


@dataclass(frozen=True)
class EvidenceFile:
    name: str
    content: str
    bytes_read: int


@dataclass(frozen=True)
class CollectionResult:
    collected: list[EvidenceFile]
    skipped: list[str]


def is_within_directory(base_dir: Path, candidate: Path) -> bool:
    base = base_dir.resolve()
    target = candidate.resolve()
    return target == base or base in target.parents


def collect_evidence(base_dir: Path, max_bytes: int) -> CollectionResult:
    collected: list[EvidenceFile] = []
    skipped: list[str] = []
    if max_bytes <= 0:
        raise ValueError("max_bytes must be positive")

    for name in sorted(ALLOWED_FILES):
        path = base_dir / name
        if not is_within_directory(base_dir, path):
            skipped.append(f"{name}: outside base directory")
            continue
        if not path.exists():
            skipped.append(f"{name}: missing")
            continue
        size = path.stat().st_size
        if size > max_bytes:
            skipped.append(f"{name}: too large")
            continue
        try:
            content = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            skipped.append(f"{name}: not utf-8 text")
            continue
        collected.append(EvidenceFile(name=name, content=content, bytes_read=size))
    return CollectionResult(collected=collected, skipped=skipped)


class EvidenceCollectionTests(unittest.TestCase):
    def setUp(self) -> None:
        self.fixture = Path(".verification-temp/month10-evidence-fixture")
        self.fixture.mkdir(parents=True, exist_ok=True)
        (self.fixture / "service.log").write_text("ERROR checkout failed\n", encoding="utf-8")
        (self.fixture / "health.json").write_text('{"status": "degraded"}\n', encoding="utf-8")
        (self.fixture / "deployments.json").write_text('{"version": "2026.05.04"}\n', encoding="utf-8")

    def test_collects_allowlisted_files(self) -> None:
        result = collect_evidence(self.fixture, max_bytes=4096)
        names = [item.name for item in result.collected]
        self.assertEqual(names, ["deployments.json", "health.json", "service.log"])
        self.assertEqual(result.skipped, [])

    def test_skips_large_file(self) -> None:
        (self.fixture / "service.log").write_text("x" * 100, encoding="utf-8")
        result = collect_evidence(self.fixture, max_bytes=10)
        self.assertIn("service.log: too large", result.skipped)

    def test_rejects_invalid_size_limit(self) -> None:
        with self.assertRaises(ValueError):
            collect_evidence(self.fixture, max_bytes=0)


if __name__ == "__main__":
    unittest.main()
```

The collector is intentionally boring. It knows the folder, knows the filenames, checks size, reads UTF-8 text, and records why files were skipped.

## ⚠️ Common Mistakes

- Using `rglob("*")` during an incident without a tight file policy.
- Trusting a user-provided path without resolving it.
- Reading massive logs into memory when only a bounded sample is needed.
- Ignoring skipped files, which leaves responders guessing about missing evidence.
- Mixing collection with deletion, restart, or remediation behavior.

## 💡 Reminder

Bounded collection is not less professional than broad collection. It is more reviewable and safer under pressure.

## 🧼 Clean-Code Lens

- Keep allowlists visible near the collector.
- Return a structured result instead of printing directly.
- Use `Path` objects for filesystem work.
- Make size limits explicit parameters.
- Test both successful collection and blocked inputs.

## 🧪 Practice Tasks

1. Add `app-config-summary.txt` to the allowlist.
2. Add a `max_files` argument and stop after that many collected files.
3. Record file modification time in `EvidenceFile`.
4. Add a test for a missing `health.json` file.
5. Change the collector to read only the last 50 log lines while still respecting size limits.

## ✅ Knowledge Check

1. Why does this lesson use an allowlist instead of scanning every file?
2. What does the size limit protect against?
3. Why should skipped files be reported?
4. What does `Path.resolve()` help the collector check?
5. Why are production paths avoided in this lesson?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: scope, arbitrary reads, performance, responder trust
  CONSIDER: resolved paths, base folder boundary, skipped evidence
  WATCH: fixture-based learning before live production access
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: pathlib](https://docs.python.org/3.14/library/pathlib.html)
- [Official Python 3.14 documentation: stat](https://docs.python.org/3.14/library/stat.html)
- [Google SRE Book: Monitoring Distributed Systems](https://sre.google/sre-book/monitoring-distributed-systems/)

## 🧭 Takeaways

- Incident evidence collection should be scoped before it starts.
- File allowlists and size limits protect privacy, performance, and clarity.
- Tests should prove unsafe collection paths are blocked.

