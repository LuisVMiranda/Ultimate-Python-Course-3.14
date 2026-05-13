# 01 - Integrity Mental Models and Authorized Scope

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain file integrity in everyday language.
- Describe what a cryptographic hash can and cannot prove.
- Keep integrity checks inside an authorized local scope.
- Build a tiny evidence record for a file.
- Avoid confusing integrity hashes with password storage.

## 🧠 Layman Explanation

Imagine sealing a box with a numbered tamper sticker. The sticker does not tell you who touched the box, but it helps you notice that the box is no longer in the exact state you recorded earlier.

A file hash plays a similar role. It turns file bytes into a compact fingerprint. If the file changes, a strong hash such as SHA-256 should produce a different fingerprint.

> Mental model: a hash is a change detector, not a complete investigation.

## 🌍 Why This Matters

Defenders use integrity checks to notice unexpected changes in scripts, configuration files, deployment artifacts, and evidence bundles. This is useful in secure development, SOC support, release review, and incident response.

The ethical boundary matters just as much as the code. You should only inspect files you own, files your team asked you to review, or local training fixtures created for practice. A beginner-friendly file integrity tool should not crawl a whole machine, read private user folders, or claim that every change is malicious.

## 📚 Concept Walkthrough

| Idea | Meaning | Practical Use |
|---|---|---|
| File integrity | Confidence that bytes match a known baseline | Notice when a script changed |
| Hash digest | Short fingerprint made from bytes | Compare current file to stored record |
| Baseline | Earlier trusted snapshot | "This is what the file looked like before" |
| Scope | Authorized folder and file types | Avoid scanning private or unrelated data |
| Evidence | Small reviewable record | Path, size, digest, and status |

Hashes are useful because they are deterministic. The same bytes produce the same digest. Different bytes should produce a different digest when the algorithm is strong enough for the job.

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
class FileEvidence:
    relative_path: str
    size_bytes: int
    sha256: str


def sha256_for_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as file:
        for chunk in iter(lambda: file.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def collect_evidence(workspace: Path, relative_name: str) -> FileEvidence:
    root = workspace.resolve()
    target = (root / relative_name).resolve()
    if root != target and root not in target.parents:
        raise ValueError("file must stay inside the authorized workspace")
    if not target.is_file():
        raise FileNotFoundError(relative_name)
    return FileEvidence(relative_name, target.stat().st_size, sha256_for_file(target))


def write_evidence(evidence: FileEvidence, destination: Path) -> None:
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(json.dumps(asdict(evidence), indent=2), encoding="utf-8")


class IntegrityMentalModelTests(unittest.TestCase):
    def setUp(self) -> None:
        self.base = Path(".verification-temp/cyber-month02-lesson01")
        if self.base.exists():
            shutil.rmtree(self.base)
        self.workspace = self.base / "workspace"
        self.workspace.mkdir(parents=True)
        (self.workspace / "settings.txt").write_text("mode=safe\n", encoding="utf-8")

    def test_collects_digest_without_file_contents(self) -> None:
        evidence = collect_evidence(self.workspace, "settings.txt")
        self.assertEqual(evidence.relative_path, "settings.txt")
        self.assertEqual(evidence.size_bytes, len((self.workspace / "settings.txt").read_bytes()))
        self.assertEqual(len(evidence.sha256), 64)

    def test_rejects_path_escape(self) -> None:
        with self.assertRaises(ValueError):
            collect_evidence(self.workspace, "../outside.txt")


if __name__ == "__main__":
    unittest.main()
```

This example records path, size, and digest. It does not place the file's private contents into the JSON report.

## ⚠️ Common Mistakes

| Mistake | Why It Hurts | Better Habit |
|---|---|---|
| Scanning everything on a computer | Violates privacy and authorization | Require one approved workspace |
| Calling every change an attack | Creates false certainty | Report "changed" and investigate context |
| Using MD5 for security decisions | MD5 has known collision weaknesses | Use SHA-256 or stronger for this course |
| Saving raw file contents in reports | Leaks private data | Store digest, size, and path metadata |
| Hashing passwords with plain SHA-256 | Password storage needs slow salted password hashing | Keep this month about file integrity |

## 💡 Reminder

Integrity evidence should help a reviewer ask better questions; it should not pretend to prove motive or identity.

## 🧼 Clean-Code Lens

- Put hashing in a small function.
- Keep workspace-boundary checks near file access.
- Store evidence as structured data, not printed guesses.
- Avoid hidden global paths.
- Test both accepted files and rejected path escapes.

## 🧪 Practice Tasks

1. Add an `algorithm` field to `FileEvidence`.
2. Add a function that records evidence for two approved files.
3. Add a report note that says the digest does not reveal file contents.
4. Add a test that a missing file raises `FileNotFoundError`.
5. Explain in your own words why this tool should not scan a whole user profile.

## ✅ Knowledge Check

1. What does a file hash help you detect?
2. Why does a changed hash not automatically prove malicious behavior?
3. Why should the tool use an authorized workspace?
4. Why should reports avoid raw file contents?
5. Why is plain SHA-256 not enough for password storage?

## 🔑 Answer-Key Pointers

```text
PRACTICE
BEGIN
  CONSIDER: algorithm field, multiple records, privacy note, missing-file test, authorization boundary
  WATCH: do not add full file contents to evidence
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: changed bytes, context needed, permission, metadata-only evidence, password hashing differs
END
```

## 🔗 Resources

- [Python 3.14 `hashlib`](https://docs.python.org/3.14/library/hashlib.html)
- [Python 3.14 `pathlib`](https://docs.python.org/3.14/library/pathlib.html)
- [Python 3.14 `json`](https://docs.python.org/3.14/library/json.html)
- [OWASP Cryptographic Storage Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Cryptographic_Storage_Cheat_Sheet.html)

## 🧭 Takeaways

- File integrity starts with a trusted baseline.
- Hashes are useful fingerprints, not complete investigations.
- Authorization and privacy are part of the technical design.
- SHA-256 is a practical baseline for this course's file-integrity examples.
- Good evidence is small, structured, and reviewable.
