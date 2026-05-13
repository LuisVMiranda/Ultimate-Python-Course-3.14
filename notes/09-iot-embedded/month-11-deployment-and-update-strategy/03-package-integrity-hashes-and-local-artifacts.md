# Package Integrity, Hashes, and Local Artifacts

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain what a package artifact is and why integrity checks matter.
- Compute a SHA-256 hash for a local file.
- Compare an expected hash with an actual file hash.
- Build a local-only package check that avoids unsafe archive extraction.

## 🧠 Layman Explanation

A package artifact is the sealed envelope that carries a release. A hash is the fingerprint on the envelope. If the fingerprint does not match the manifest, you do not open the envelope and you definitely do not install it.

> Key mental model: before a device trusts package contents, the release process must prove the local file is the expected file.

## 🌍 Why This Matters

Device packages can be corrupted by bad downloads, interrupted copies, manual mistakes, or tampering. In real systems, cryptographic signatures and secure delivery are also required. This lesson starts with a simpler local integrity habit: calculate the hash of the file you have and compare it to the hash the release manifest expected.

| Check | What it catches | What it does not prove |
|---|---|---|
| File exists | Missing artifact | File is safe |
| File size | Empty or strange package | Correct contents |
| SHA-256 hash | Changed bytes | Who authorized the package |
| ZIP listing | Expected names exist | Safe extraction or production readiness |

## 📚 Concept Walkthrough

Python's `hashlib` module can calculate SHA-256. The safe pattern is to read the file in chunks so large packages do not need to fit in memory. For ZIP files, `zipfile` can list contents without extracting them. Listing is safer than extracting during early review because archive extraction has path and overwrite risks.

This lesson intentionally avoids executing package contents. A release checklist should answer "does this local artifact match the manifest?" before any future installer or device updater is considered.

## 💻 Code Example

```python
import hashlib
import zipfile
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class PackageCheck:
    ok: bool
    reason: str
    actual_sha256: str | None = None
    names: tuple[str, ...] = ()


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as file:
        for chunk in iter(lambda: file.read(1024 * 64), b""):
            digest.update(chunk)
    return digest.hexdigest()


def safe_zip_names(path: Path) -> tuple[str, ...]:
    with zipfile.ZipFile(path) as archive:
        names = tuple(sorted(archive.namelist()))
    for name in names:
        parts = Path(name).parts
        if Path(name).is_absolute() or ".." in parts:
            raise ValueError("archive contains unsafe path names")
    return names


def check_package(package_path: Path, expected_sha256: str) -> PackageCheck:
    if package_path.is_absolute():
        return PackageCheck(False, "package path must be relative")
    if not package_path.exists():
        return PackageCheck(False, "package file is missing")
    if not package_path.is_file():
        return PackageCheck(False, "package path is not a file")
    if package_path.stat().st_size == 0:
        return PackageCheck(False, "package file is empty")

    actual = sha256_file(package_path)
    if actual != expected_sha256.lower():
        return PackageCheck(False, "package hash does not match manifest", actual)

    try:
        names = safe_zip_names(package_path)
    except (zipfile.BadZipFile, ValueError) as exc:
        return PackageCheck(False, f"zip inspection failed: {exc}", actual)

    required = {"app/main.py", "release-notes.txt"}
    if not required.issubset(set(names)):
        return PackageCheck(False, "package is missing required teaching files", actual, names)

    return PackageCheck(True, "package passed local integrity checks", actual, names)
```

This function checks a local artifact but does not install it. In real deployment, this would still be only one gate among signatures, authorization, staged rollout, telemetry, hardware safety review, and rollback approval.

## ⚠️ Common Mistakes

- Reading an entire large package into memory at once.
- Extracting a ZIP file before inspecting names.
- Treating a matching hash as proof that the package is authorized.
- Using weak or outdated checksum habits for security decisions.
- Letting package paths point outside the local release workspace.

## 💡 Reminder

A hash mismatch means stop. It is not a warning to ignore and it is not something the script should "fix" by updating the manifest.

## 🧼 Clean-Code Lens

- Keep hashing, ZIP inspection, and policy checks separate.
- Return structured check results instead of printing scattered messages.
- Avoid extraction in release review examples.
- Use chunked file reads for memory-friendly hashing.

## 🧪 Practice Tasks

1. Add a maximum package size rule for the teaching release.
2. Add a required `manifest.json` file inside the ZIP listing.
3. Write a check that rejects archives with more than 100 files.
4. Explain why a real updater needs signatures, not only hashes.

## ✅ Knowledge Check

1. What does a SHA-256 hash compare?
2. Why does the example read the file in chunks?
3. Why does the code list ZIP names instead of extracting the archive?
4. What does a matching hash not prove by itself?
5. Why should a package path stay inside the local release workspace?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: file bytes, chunked memory use, extraction risk, authorization gap, path boundary
  WATCH: treating hash match as complete deployment security
END

PRACTICE
BEGIN
  CONSIDER: file size limit, required internal names, file count, signatures versus hashes
  WATCH: extracting untrusted archives or running package code
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: hashlib](https://docs.python.org/3.14/library/hashlib.html)
- [Official Python 3.14 documentation: pathlib](https://docs.python.org/3.14/library/pathlib.html)
- [Official Python 3.14 documentation: zipfile](https://docs.python.org/3.14/library/zipfile.html)
- [Official Python 3.14 documentation: shutil archive warnings](https://docs.python.org/3.14/library/shutil.html)

## 🧭 Takeaways

- Package integrity starts with checking the local artifact against the manifest.
- ZIP files should be inspected cautiously before any extraction is considered.
- Hashes are useful but do not replace signatures, authorization, rollout policy, or safety review.
