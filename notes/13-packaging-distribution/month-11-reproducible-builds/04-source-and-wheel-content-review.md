# Source And Wheel Content Review

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Inspect source-distribution-shaped and wheel-shaped archives locally.
- Compare archive contents against expected package evidence.
- Detect private markers and suspicious archive paths.
- Explain why archive review supports reproducible release trust.

## 🧠 Layman Explanation

An artifact is a box. A label on the box tells you what should be inside, but a responsible maintainer still opens the box before shipping it.

> Key mental model: reproducible release review checks both the artifact fingerprint and the artifact contents.

Python source distributions are tar archives, while wheels are zip archives. You do not need to install them to inspect their file lists. Safe inspection means listing members, checking names, and avoiding unsafe extraction patterns.

## 🌍 Why This Matters

A source distribution may contain files that are not installed, such as tests, docs, and license files. A wheel should contain what installers need to install. Professional packaging review asks whether those files make sense for the release and whether private markers, secrets, build leftovers, or strange paths slipped in.

This lesson creates tiny local archive files for practice. They are fictional and intentionally simple. The code does not build packages, install packages, extract untrusted archives, or contact any package index.

## 📚 Concept Walkthrough

| Artifact Kind | Archive Type | Review Focus |
|---|---|---|
| Source distribution | `.tar.gz` | Source files, metadata, license, docs, tests if intended |
| Wheel | `.whl` zip archive | Installed package files and `.dist-info` metadata |
| Manifest | Report of names and hashes | Stable review evidence |
| Suspicious path | Absolute or parent-traversal member | Extraction risk |
| Private marker | Secret-like or private-data-like content | Publication blocker |

Listing archive members is not the same as proving the code is correct. It is one release evidence layer.

## 💻 Code Example

This script creates fictional source and wheel archives, inspects their member names, checks path safety, and writes a report under `generated/month11-archive-review/`.

```python
from pathlib import Path, PurePosixPath
import json
import tarfile
import zipfile


SDIST_FILES = {
    "ticket-notes-0.9.0/pyproject.toml": "[project]\nname = \"ticket-notes\"\n",
    "ticket-notes-0.9.0/src/ticket_notes/__init__.py": "__version__ = '0.9.0'\n",
    "ticket-notes-0.9.0/README.md": "# Ticket Notes\n",
    "ticket-notes-0.9.0/LICENSE": "Fictional training license.\n",
}

WHEEL_FILES = {
    "ticket_notes/__init__.py": "__version__ = '0.9.0'\n",
    "ticket_notes-0.9.0.dist-info/METADATA": "Name: ticket-notes\nVersion: 0.9.0\n",
    "ticket_notes-0.9.0.dist-info/WHEEL": "Wheel-Version: 1.0\n",
    "ticket_notes-0.9.0.dist-info/RECORD": "",
}

PRIVATE_MARKERS = ("secret=", "password", ".env", "customer:")


def create_sdist(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    staging = path.parent / "sdist-staging"
    for relative_path, content in SDIST_FILES.items():
        file_path = staging / relative_path
        file_path.parent.mkdir(parents=True, exist_ok=True)
        file_path.write_text(content, encoding="utf-8")
    with tarfile.open(path, "w:gz") as archive:
        for file_path in sorted(staging.rglob("*")):
            if file_path.is_file():
                archive.add(file_path, arcname=file_path.relative_to(staging).as_posix())


def create_wheel(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(path, "w") as archive:
        for relative_path, content in sorted(WHEEL_FILES.items()):
            archive.writestr(relative_path, content)


def safe_archive_name(name: str) -> bool:
    parsed = PurePosixPath(name)
    return not parsed.is_absolute() and ".." not in parsed.parts


def inspect_sdist(path: Path) -> list[str]:
    with tarfile.open(path, "r:gz") as archive:
        return sorted(member.name for member in archive.getmembers() if member.isfile())


def inspect_wheel(path: Path) -> list[str]:
    with zipfile.ZipFile(path) as archive:
        return sorted(name for name in archive.namelist() if not name.endswith("/"))


def content_has_private_markers(path: Path) -> list[str]:
    markers: set[str] = set()
    if path.suffix == ".whl":
        with zipfile.ZipFile(path) as archive:
            for name in archive.namelist():
                text = archive.read(name).decode("utf-8", errors="ignore").lower()
                markers.update(marker for marker in PRIVATE_MARKERS if marker in text)
    else:
        with tarfile.open(path, "r:gz") as archive:
            for member in archive.getmembers():
                if member.isfile():
                    extracted = archive.extractfile(member)
                    if extracted is not None:
                        text = extracted.read().decode("utf-8", errors="ignore").lower()
                        markers.update(marker for marker in PRIVATE_MARKERS if marker in text)
    return sorted(markers)


def review_archive(name: str, members: list[str], markers: list[str]) -> dict[str, object]:
    unsafe = [member for member in members if not safe_archive_name(member)]
    return {
        "artifact": name,
        "member_count": len(members),
        "members": members,
        "unsafe_paths": unsafe,
        "private_markers": markers,
        "review_blocked": bool(unsafe or markers),
    }


def main() -> None:
    root = Path("generated/month11-archive-review")
    sdist = root / "ticket_notes-0.9.0.tar.gz"
    wheel = root / "ticket_notes-0.9.0-py3-none-any.whl"
    report_path = root / "archive-content-report.json"

    create_sdist(sdist)
    create_wheel(wheel)
    report = {
        "source_distribution": review_archive(
            sdist.name,
            inspect_sdist(sdist),
            content_has_private_markers(sdist),
        ),
        "wheel": review_archive(
            wheel.name,
            inspect_wheel(wheel),
            content_has_private_markers(wheel),
        ),
        "archives_extracted_to_install_location": False,
    }
    report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"Wrote {report_path}")


if __name__ == "__main__":
    main()
```

The example lists archive contents and reads controlled local files. In real security-sensitive review, use mature tooling and avoid extracting untrusted archives directly into important locations.

## ⚠️ Common Mistakes

- Installing an artifact before inspecting what it contains.
- Extracting untrusted archives into project or home folders.
- Assuming a wheel and source distribution should contain identical file lists.
- Ignoring `.dist-info` metadata in wheel review.
- Treating private markers as harmless because the package is fictional.

## 💡 Reminder

Open the box before shipping it, but open it carefully and locally.

## 🧼 Clean-Code Lens

- Keep archive creation, inspection, and policy checks separate.
- Treat path traversal as a blocker.
- Use `tarfile` and `zipfile` intentionally for their matching archive types.
- Decode archive text with explicit error handling during marker scans.
- Record whether installation or extraction happened.

## 🧪 Practice Tasks

1. Add a fake `tests/` file to the source distribution and decide whether it belongs there.
2. Add a private marker to `README.md` and inspect the report.
3. Add a `../outside.txt` archive member in a controlled copy and explain why it is unsafe.
4. Add a wheel metadata check that requires a `METADATA` file.
5. Write a release note explaining why source and wheel contents differ.

## ✅ Knowledge Check

1. Why do source distributions and wheels often contain different files?
2. Why should suspicious archive paths block review?
3. What does `.dist-info` metadata help reviewers inspect?
4. Why is archive inspection not the same as package installation testing?
5. Why should private markers block a public artifact review?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: source evidence, installed files, metadata purpose
END

QUESTION 2
BEGIN
  CONSIDER: extraction safety, parent traversal, absolute path
END

QUESTION 3
BEGIN
  CONSIDER: package name, version, wheel metadata, record
END

QUESTION 4
BEGIN
  CONSIDER: file listing, behavior testing, separate gates
END

QUESTION 5
BEGIN
  CONSIDER: public release, secrets, customer data, private infrastructure
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: tarfile](https://docs.python.org/3.14/library/tarfile.html)
- [Official Python 3.14 documentation: zipfile](https://docs.python.org/3.14/library/zipfile.html)
- [Official Python 3.14 documentation: pathlib](https://docs.python.org/3.14/library/pathlib.html)
- [Python Packaging User Guide: Source distribution format](https://packaging.python.org/en/latest/specifications/source-distribution-format/)
- [Python Packaging User Guide: Binary distribution format](https://packaging.python.org/specifications/binary-distribution-format/)

## 🧭 Takeaways

- Artifact review checks both fingerprints and contents.
- Source distributions and wheels have different jobs, so their contents differ.
- Safe local archive inspection helps catch private markers, suspicious paths, and missing metadata before release.
