# 04 - Manifests, Baselines, and Evidence

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain what a baseline manifest is.
- Store file integrity evidence in JSON.
- Use relative paths to keep reports portable.
- Include metadata without leaking file contents.
- Write deterministic manifest output for testing.

## 🧠 Layman Explanation

A manifest is a packing list. It says what files are expected and what fingerprint each one had when you recorded the list.

The baseline is the first trusted packing list. Later, you compare a new packing list against it.

> Mental model: a manifest is the receipt for the files you agreed to watch.

## 🌍 Why This Matters

Professional teams need evidence they can review later. A digest printed to the terminal is easy to lose. A JSON manifest can be committed to a training repo, attached to a ticket, or compared by another script.

The manifest must be careful. It should store enough evidence to compare files, but not raw secrets or private file contents.

## 📚 Concept Walkthrough

| Manifest Field | Purpose | Privacy Note |
|---|---|---|
| `relative_path` | Identifies file inside workspace | Avoids absolute user folders |
| `size_bytes` | Helps explain changes | Does not reveal full content |
| `sha256` | Main integrity fingerprint | Still should be handled as evidence |
| `status` | Later comparison result | Not used in the baseline |
| `generated_by` | Tool/version context | Supports review handoff |

Deterministic output means the same inputs produce the same JSON ordering. That makes tests and reviews easier.

## 💻 Code Example

```python
from __future__ import annotations

import hashlib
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


def sha256_for_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as file:
        for chunk in iter(lambda: file.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def build_manifest(workspace: Path, suffixes: set[str]) -> list[ManifestEntry]:
    root = workspace.resolve()
    entries: list[ManifestEntry] = []
    for path in sorted(root.rglob("*")):
        if not path.is_file() or path.suffix.lower() not in suffixes:
            continue
        resolved = path.resolve()
        if root not in resolved.parents:
            continue
        relative_path = resolved.relative_to(root).as_posix()
        entries.append(ManifestEntry(relative_path, resolved.stat().st_size, sha256_for_file(resolved)))
    return entries


def write_manifest(entries: list[ManifestEntry], destination: Path) -> None:
    payload = {
        "generated_by": "training-file-integrity-manifest",
        "entries": [asdict(entry) for entry in entries],
    }
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(json.dumps(payload, indent=2, sort_keys=True), encoding="utf-8")


def read_manifest(path: Path) -> list[ManifestEntry]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    return [ManifestEntry(**item) for item in payload["entries"]]


class ManifestTests(unittest.TestCase):
    def setUp(self) -> None:
        self.base = Path(".verification-temp/cyber-month02-lesson04")
        if self.base.exists():
            shutil.rmtree(self.base)
        self.workspace = self.base / "workspace"
        self.workspace.mkdir(parents=True)
        (self.workspace / "app.py").write_text("print('hello')\n", encoding="utf-8")
        (self.workspace / "secret.tmp").write_text("do not include\n", encoding="utf-8")

    def test_manifest_uses_relative_paths_and_allowed_suffixes(self) -> None:
        entries = build_manifest(self.workspace, {".py"})
        self.assertEqual([entry.relative_path for entry in entries], ["app.py"])
        self.assertEqual(entries[0].size_bytes, len((self.workspace / "app.py").read_bytes()))

    def test_write_and_read_manifest(self) -> None:
        manifest_path = self.base / "manifest.json"
        entries = build_manifest(self.workspace, {".py"})
        write_manifest(entries, manifest_path)
        loaded = read_manifest(manifest_path)
        self.assertEqual(loaded, entries)


if __name__ == "__main__":
    unittest.main()
```

This manifest stores relative paths, sizes, and SHA-256 digests. It deliberately ignores `.tmp` files because the caller gave a suffix allowlist.

## ⚠️ Common Mistakes

| Mistake | Why It Hurts | Better Approach |
|---|---|---|
| Storing absolute paths | Leaks user or machine structure | Store paths relative to the workspace |
| Mixing generated output into input | Reruns review their own reports | Put output outside the scanned folder |
| Forgetting sort order | Reports change randomly | Sort paths before writing |
| Storing file text in JSON | Leaks data and makes reports huge | Store metadata and digest only |
| No tool context | Reviewers cannot trace source | Add a `generated_by` or version field |

## 💡 Reminder

The manifest should be enough to compare integrity, not enough to recreate private files.

## 🧼 Clean-Code Lens

- Use a data class for one manifest entry.
- Keep manifest building separate from JSON writing.
- Use `sort_keys=True` for stable JSON objects.
- Keep output directories separate from scanned directories.
- Make suffix policy explicit at the call site.

## 🧪 Practice Tasks

1. Add an `algorithm` field to each manifest entry.
2. Add a `created_for` field to the manifest payload.
3. Add a test that `.tmp` files are excluded.
4. Add a function that counts manifest entries by suffix.
5. Write a short note explaining why absolute paths can leak information.

## ✅ Knowledge Check

1. What is a baseline manifest?
2. Why are relative paths better than absolute paths in training reports?
3. Why should manifest output be deterministic?
4. Why should generated reports stay outside the scanned folder?
5. What evidence does this manifest intentionally avoid storing?

## 🔑 Answer-Key Pointers

```text
PRACTICE
BEGIN
  CONSIDER: algorithm, owner/context, excluded suffix test, suffix counts, path privacy
  WATCH: do not store raw file contents
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: trusted snapshot, privacy, stable review, rerun safety, no full contents
END
```

## 🔗 Resources

- [Python 3.14 `json`](https://docs.python.org/3.14/library/json.html)
- [Python 3.14 `dataclasses`](https://docs.python.org/3.14/library/dataclasses.html)
- [Python 3.14 `pathlib`](https://docs.python.org/3.14/library/pathlib.html)
- [Python 3.14 `hashlib`](https://docs.python.org/3.14/library/hashlib.html)

## 🧭 Takeaways

- A baseline manifest is a trusted snapshot for later comparison.
- Relative paths make reports more portable and less revealing.
- Deterministic JSON supports review and tests.
- Evidence should be useful without exposing file contents.
- Manifest design is part of defensive engineering.
