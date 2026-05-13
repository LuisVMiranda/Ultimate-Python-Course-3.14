# 02 - Triage Scope, Evidence, and Chain of Custody

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain evidence handling in beginner-friendly language.
- Create a basic evidence record for a local training file.
- Compute a SHA-256 hash for integrity notes.
- Record who observed, copied, and reviewed a file.
- Avoid changing original evidence during triage support.

## 🧠 Layman Explanation

Evidence handling is like borrowing an important document from a locked cabinet. You should note who opened the cabinet, what document was copied, when it happened, where the copy went, and how another person can confirm the copy still matches.

In Python, the "confirm the copy still matches" part often starts with a hash. A hash is a short fingerprint of file contents. If the file changes, the fingerprint changes.

> Mental model: chain of custody is a trustworthy receipt for evidence movement.

## 🌍 Why This Matters

Incident responders often need logs, screenshots, configuration files, support notes, and exported alerts. Even in a training environment, learners should practice preserving originals, copying only approved files, and recording enough detail for another reviewer.

Hashing does not prove a file is truthful. It proves that a specific set of bytes stayed the same after the hash was recorded.

## 📚 Concept Walkthrough

| Evidence Detail | Why It Matters | Python Technique |
|---|---|---|
| Source path | Shows where the file came from | Store path relative to approved root |
| Copy path | Shows where the bundle stored it | Write to a separate output folder |
| SHA-256 | Detects later content changes | Use `hashlib.file_digest()` |
| Observer | Records who handled it | Keep a non-empty owner field |
| Timestamp | Orders handling events | Use timezone-aware UTC time |

## 💻 Code Example

```python
from __future__ import annotations

import hashlib
import shutil
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path


def workspace_temp_base() -> Path:
    base = Path.cwd() / ".verification-temp" / "month10-lesson02"
    base.mkdir(parents=True, exist_ok=True)
    return base


@dataclass(frozen=True)
class EvidenceRecord:
    source_name: str
    copy_name: str
    sha256: str
    byte_size: int
    observed_by: str
    collected_at_utc: str


def sha256_file(path: Path) -> str:
    with path.open("rb") as file_obj:
        return hashlib.file_digest(file_obj, "sha256").hexdigest()


def copy_with_record(source: Path, destination_dir: Path, observed_by: str) -> EvidenceRecord:
    if not source.is_file():
        raise ValueError("source must be an approved file")
    if not observed_by.strip():
        raise ValueError("observer is required")
    destination_dir.mkdir(parents=True, exist_ok=True)
    copy_path = destination_dir / source.name
    shutil.copy2(source, copy_path)
    return EvidenceRecord(
        source_name=source.name,
        copy_name=copy_path.name,
        sha256=sha256_file(copy_path),
        byte_size=copy_path.stat().st_size,
        observed_by=observed_by,
        collected_at_utc=datetime.now(UTC).isoformat(timespec="seconds"),
    )


def main() -> None:
    root = workspace_temp_base()
    source = root / "auth-log.txt"
    bundle = root / "bundle"
    source.write_text("2026-05-05T10:00:00Z login failed for training-user\n", encoding="utf-8")
    record = copy_with_record(source, bundle, "security-analyst")
    print(record)


if __name__ == "__main__":
    main()
```

The code copies a local fixture into a bundle and hashes the copy. In a larger workflow, you would also hash the source before and after copying, but this small example keeps one idea visible.

## ⚠️ Common Mistakes

- Editing the original file to "clean it up" before copying.
- Using MD5 or SHA-1 for security evidence because the names are familiar.
- Recording local time without timezone context.
- Saving evidence copies beside the files being collected.
- Forgetting the human fields: observer, approver, owner, and handoff target.

## 💡 Reminder

A hash is an integrity note, not a truth detector. It tells you whether bytes changed after the hash was recorded.

## 🧼 Clean-Code Lens

- Keep hashing in a dedicated function.
- Use `copy2()` when metadata preservation is useful, while remembering it cannot preserve every platform-specific detail.
- Store evidence records as structured data instead of prose-only notes.
- Use timezone-aware UTC timestamps for handoff consistency.
- Make invalid collection requests fail loudly.

## 🧪 Practice Tasks

1. Add a `source_sha256` field and compare it with the copied file's hash.
2. Add an `incident_id` field to the evidence record.
3. Write a function that rejects empty files unless the request explicitly allows them.
4. Explain why output bundles should not be placed inside the source folder.
5. Create two fixture files and sort their records by source name.

## ✅ Knowledge Check

1. What does a file hash prove during evidence handling?
2. Why should a script copy evidence instead of editing originals?
3. Why is UTC useful in incident reports?
4. What should a basic chain-of-custody record include?
5. Why is `copy2()` helpful but not a complete forensic guarantee?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: bytes, integrity, later comparison, not truth
END

QUESTION 2
BEGIN
  CONSIDER: preserve source, audit trail, repeatability, review confidence
END

QUESTION 3
BEGIN
  CONSIDER: time zones, ordering, handoff, distributed teams
END

QUESTION 4
BEGIN
  CONSIDER: source, copy, hash, observer, timestamp, incident id
END

QUESTION 5
BEGIN
  CONSIDER: metadata limits, platform differences, ACLs, still better than plain copy
END
```

## 🔗 Resources

- [Python 3.14 `hashlib`](https://docs.python.org/3.14/library/hashlib.html)
- [Python 3.14 `shutil`](https://docs.python.org/3.14/library/shutil.html)
- [Python 3.14 `datetime`](https://docs.python.org/3.14/library/datetime.html)
- [Python 3.14 `pathlib`](https://docs.python.org/3.14/library/pathlib.html)
- [NIST SP 800-61 Rev. 2: Computer Security Incident Handling Guide](https://csrc.nist.gov/pubs/sp/800/61/r2/final)

## 🧭 Takeaways

- Evidence records make file handling reviewable.
- SHA-256 is a practical default for beginner integrity notes.
- Preserve originals and work from copies.
- Chain-of-custody notes combine technical facts and human ownership.
