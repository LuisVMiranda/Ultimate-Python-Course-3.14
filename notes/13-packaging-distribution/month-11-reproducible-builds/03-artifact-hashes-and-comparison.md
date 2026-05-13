# Artifact Hashes And Comparison

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Calculate SHA-256 hashes for artifact files.
- Compare two artifact folders without trusting file names alone.
- Explain why changed hashes need investigation.
- Write a local comparison report with clear blockers and warnings.

## 🧠 Layman Explanation

File names are labels. Hashes are fingerprints. Two files can have the same name and different contents, just like two folders can both be called "final" while only one is actually ready.

> Key mental model: a release artifact is not reviewed until its bytes are reviewed.

When maintainers compare artifacts, they should compare names, expected kinds, sizes, and cryptographic hashes. A matching name is helpful. A matching hash is much stronger evidence that the exact content matches.

## 🌍 Why This Matters

Package releases often include multiple files: a source distribution and one or more wheels. Reviewers need to know whether the artifact set changed between two builds, between a local build and a CI build, or between a candidate folder and a release folder.

This lesson creates fake artifact files as plain local files. It does not build packages or upload anything. The goal is to practice deterministic artifact comparison before touching real release tooling.

## 📚 Concept Walkthrough

| Evidence | What It Shows | What It Does Not Show |
|---|---|---|
| File name | Claimed package, version, and kind | Actual content |
| File size | Rough content change signal | Safety or correctness |
| SHA-256 hash | Exact byte fingerprint | Intent or code quality |
| Artifact set | Which files are present | Whether users should install them |
| Comparison report | What changed between folders | Whether approval is granted |

Hash comparison works best when the artifact set is expected in advance. Surprise files should be investigated even when their hashes are stable.

## 💻 Code Example

This script creates two local artifact folders, compares them, and writes a JSON report under `generated/month11-artifact-comparison/`.

```python
from pathlib import Path
import hashlib
import json


ARTIFACTS_A = {
    "ticket_notes-0.9.0-py3-none-any.whl": "wheel-bytes-v1\n",
    "ticket_notes-0.9.0.tar.gz": "source-bytes-v1\n",
}

ARTIFACTS_B = {
    "ticket_notes-0.9.0-py3-none-any.whl": "wheel-bytes-v1\n",
    "ticket_notes-0.9.0.tar.gz": "source-bytes-v1\n",
}


def write_artifacts(root: Path, artifacts: dict[str, str]) -> None:
    root.mkdir(parents=True, exist_ok=True)
    for filename, content in artifacts.items():
        (root / filename).write_text(content, encoding="utf-8")


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as file:
        for chunk in iter(lambda: file.read(8192), b""):
            digest.update(chunk)
    return digest.hexdigest()


def artifact_manifest(root: Path) -> dict[str, dict[str, object]]:
    manifest: dict[str, dict[str, object]] = {}
    for path in sorted(root.iterdir()):
        if path.is_file():
            manifest[path.name] = {
                "size": path.stat().st_size,
                "sha256": sha256_file(path),
            }
    return manifest


def compare_manifests(
    expected: dict[str, dict[str, object]],
    actual: dict[str, dict[str, object]],
) -> dict[str, object]:
    expected_names = set(expected)
    actual_names = set(actual)
    common_names = sorted(expected_names & actual_names)
    changed = [
        name
        for name in common_names
        if expected[name]["sha256"] != actual[name]["sha256"]
    ]

    return {
        "missing": sorted(expected_names - actual_names),
        "unexpected": sorted(actual_names - expected_names),
        "changed": changed,
        "matching": [
            name
            for name in common_names
            if expected[name]["sha256"] == actual[name]["sha256"]
        ],
        "ready_for_review": not changed
        and not (expected_names - actual_names)
        and not (actual_names - expected_names),
    }


def main() -> None:
    base = Path("generated/month11-artifact-comparison")
    expected_root = base / "expected-artifacts"
    actual_root = base / "actual-artifacts"
    report_path = base / "artifact-comparison-report.json"

    write_artifacts(expected_root, ARTIFACTS_A)
    write_artifacts(actual_root, ARTIFACTS_B)
    expected = artifact_manifest(expected_root)
    actual = artifact_manifest(actual_root)
    report = {
        "expected": expected,
        "actual": actual,
        "comparison": compare_manifests(expected, actual),
        "live_publish_attempted": False,
    }
    report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"Wrote {report_path}")


if __name__ == "__main__":
    main()
```

Try changing one string in `ARTIFACTS_B`. The file name will stay the same, but the hash comparison will show a changed artifact.

## ⚠️ Common Mistakes

- Assuming a file is unchanged because its name did not change.
- Ignoring unexpected artifacts in a release folder.
- Comparing only file sizes.
- Treating a changed hash as automatically bad instead of requiring investigation.
- Publishing before the final artifact set is written down.

## 💡 Reminder

When artifact bytes change, the release story changes. Investigate first, approve later.

## 🧼 Clean-Code Lens

- Keep hashing logic small and reusable.
- Compare sorted file names for stable reports.
- Separate manifest creation from comparison policy.
- Use explicit fields for `missing`, `unexpected`, `changed`, and `matching`.
- Keep the report local and free of credentials.

## 🧪 Practice Tasks

1. Remove the source distribution from `ARTIFACTS_B` and predict the report.
2. Add an unexpected `.zip` file and explain why it should block review.
3. Change only artifact content and explain why size may or may not change.
4. Add an `artifact_kind` field that classifies `.whl` and `.tar.gz`.
5. Write a short maintainer note for a changed hash.

## ✅ Knowledge Check

1. Why are hashes stronger evidence than file names?
2. What should a reviewer do when an artifact hash changes?
3. Why does the report track unexpected files?
4. Why is file size not enough for artifact comparison?
5. What does `ready_for_review` mean in this example?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: byte fingerprint, exact content, label limits
END

QUESTION 2
BEGIN
  CONSIDER: investigate, explain, approve separately
END

QUESTION 3
BEGIN
  CONSIDER: release set, surprise artifact, user risk
END

QUESTION 4
BEGIN
  CONSIDER: collisions of size, hidden content differences
END

QUESTION 5
BEGIN
  CONSIDER: comparison passed, still needs human release decision
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: hashlib](https://docs.python.org/3.14/library/hashlib.html)
- [Official Python 3.14 documentation: pathlib](https://docs.python.org/3.14/library/pathlib.html)
- [Official Python 3.14 documentation: json](https://docs.python.org/3.14/library/json.html)
- [Python Packaging User Guide: Package formats](https://packaging.python.org/en/latest/discussions/package-formats/)
- [Python Packaging User Guide: Binary distribution format](https://packaging.python.org/specifications/binary-distribution-format/)

## 🧭 Takeaways

- Artifact review must inspect bytes, not just names.
- Hash comparisons help detect changed, missing, and unexpected release files.
- A passing comparison supports review; it does not grant publish approval.
