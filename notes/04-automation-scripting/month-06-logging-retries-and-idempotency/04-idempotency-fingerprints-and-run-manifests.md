# Idempotency, Fingerprints, and Run Manifests

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain idempotency in plain language.
- Use file fingerprints to detect changed inputs.
- Write a JSON run manifest that supports safe reruns.
- Avoid duplicate side effects after a script is interrupted.

## 🧠 Layman Explanation

An idempotent script is safe to run again. If the first run was interrupted, the second run can look at evidence from the first run and continue or skip the right work instead of making a mess.

> Key mental model: reruns are normal, so the script should remember enough to behave calmly.

## 🌍 Why This Matters

Automation rarely runs in perfect conditions. Power fails, network drives disconnect, schedulers start jobs twice, and humans rerun commands when they are uncertain. A manifest gives the script a memory of what it saw and what it produced.

| Tool | Purpose | Safe Rerun Benefit |
|---|---|---|
| Fingerprint | Detect file content change | Skip unchanged work |
| Manifest | Store run evidence | Explain decisions later |
| Relative name | Identify a file safely | Avoid leaking full paths |
| Status | Describe result | Separate success, review, failure |

## 📚 Concept Walkthrough

A fingerprint is usually a hash of file bytes. If the bytes change, the hash changes. For a backup checker, fingerprints help compare a source file with its backed-up copy.

A manifest is a structured record of the run. It should contain enough evidence to audit the run, but not raw private file contents. For beginner automation, JSON is a practical manifest format because Python's standard library supports it directly.

## 💻 Code Example

```python
import hashlib
import json
from dataclasses import asdict, dataclass
from pathlib import Path


@dataclass(frozen=True)
class FileFingerprint:
    relative_name: str
    sha256: str
    size_bytes: int


@dataclass(frozen=True)
class RunManifest:
    job_name: str
    status: str
    files_checked: int
    review_items: int
    fingerprints: list[FileFingerprint]


def fingerprint_file(root: Path, path: Path) -> FileFingerprint:
    relative_name = path.relative_to(root).as_posix()
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    return FileFingerprint(relative_name=relative_name, sha256=digest, size_bytes=path.stat().st_size)


def build_manifest(root: Path) -> RunManifest:
    files = sorted(path for path in root.rglob("*") if path.is_file())
    fingerprints = [fingerprint_file(root, path) for path in files]
    return RunManifest(
        job_name="backup-fingerprint-check",
        status="success",
        files_checked=len(fingerprints),
        review_items=0,
        fingerprints=fingerprints,
    )


def save_manifest(path: Path, manifest: RunManifest) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = asdict(manifest)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True), encoding="utf-8")


workspace = Path(".verification-temp") / "lesson04-idempotency"
source = workspace / "source"
source.mkdir(parents=True, exist_ok=True)
(source / "orders.txt").write_text("order_count=12\n", encoding="utf-8")
(source / "summary.txt").write_text("ready\n", encoding="utf-8")

manifest = build_manifest(source)
save_manifest(workspace / "manifest.json", manifest)

print(manifest.files_checked)
print(manifest.fingerprints[0].relative_name)
```

The manifest stores relative names, sizes, and hashes. It does not store full machine paths or file contents. That makes it safer to attach to an internal ticket or keep as run history.

## ⚠️ Common Mistakes

- Calling a script idempotent just because it has a dry-run mode.
- Storing raw file contents in a manifest when a hash would be enough.
- Using absolute paths in public reports.
- Skipping fingerprint checks and relying only on filenames.
- Updating the manifest before the important output is actually written.

## 💡 Reminder

Idempotency is a behavior you design, not a label you add at the end.

## 🧼 Clean-Code Lens

- Write outputs with predictable names.
- Store enough metadata to explain skip decisions.
- Prefer relative paths in manifests and reports.
- Write manifests after the checked work succeeds.
- Keep fingerprinting in a small function that can be tested.

## 🧪 Practice Tasks

1. Change `orders.txt` and confirm its fingerprint changes.
2. Add a nested folder and inspect the relative name.
3. Add a `created_at` field to the manifest.
4. Explain why hashes are useful but do not prove the backup is restorable by themselves.
5. Design a skip rule that compares current fingerprints with the previous manifest.

## ✅ Knowledge Check

1. What does idempotency mean for automation?
2. Why are file hashes useful in backup checks?
3. Why should reports prefer relative names over absolute paths?
4. What should a manifest store instead of raw file contents?
5. Why should a manifest usually be written after outputs succeed?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: safe rerun, content change detection, privacy, metadata/hash, accurate evidence
  WATCH: fingerprint is evidence, not a complete restore test
END

PRACTICE
BEGIN
  CONSIDER: sha256 changes, nested relative path, timestamp, restore drill, previous manifest
  WATCH: avoid absolute local paths in shareable artifacts
END
```

## 🔗 Resources

- [Official Python 3.14 `hashlib` documentation](https://docs.python.org/3.14/library/hashlib.html)
- [Official Python 3.14 `json` documentation](https://docs.python.org/3.14/library/json.html)
- [Official Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)
- [Official Python 3.14 `dataclasses` documentation](https://docs.python.org/3.14/library/dataclasses.html)

## 🧭 Takeaways

- Idempotent scripts are designed for reruns and interruptions.
- Fingerprints help detect changed file contents.
- Manifests should preserve evidence without exposing private data.
