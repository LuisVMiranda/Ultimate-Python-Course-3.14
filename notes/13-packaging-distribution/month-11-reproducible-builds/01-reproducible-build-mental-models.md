# Reproducible Build Mental Models

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain reproducible builds in everyday language.
- Distinguish repeatable runs, reproducible evidence, and release trust.
- Record source-file fingerprints for a fictional package.
- Describe why hashes support review but do not replace human approval.

## 🧠 Layman Explanation

A reproducible build is like a recipe that another careful cook can follow and get the same cake. If the ingredients, oven, timing, and steps are recorded clearly, a second person has a fair chance of confirming the result. If those details are missing, the final cake may look right, but nobody can explain exactly how it happened.

> Key mental model: reproducibility is the ability to explain and repeat the path from source to artifact.

In packaging, the "cake" is a distribution artifact such as a wheel or source distribution. The "recipe" includes source files, `pyproject.toml`, build backend, dependency inputs, Python version, platform details, timestamps, generated files, and the exact artifacts released.

## 🌍 Why This Matters

Professional teams do not publish packages because a local folder "looks fine." They need evidence. Reproducible build thinking helps maintainers answer questions like:

- Which source files were used?
- Which metadata described the release?
- Which artifact files were reviewed?
- Did a later build produce the same hashes?
- What still needs human approval?

This is especially important for internal tools, open-source releases, regulated environments, and security-sensitive packages. Reproducibility does not prove that the software is safe, but it makes the release easier to inspect, compare, and audit.

## 📚 Concept Walkthrough

| Term | Plain Meaning | Packaging Example |
|---|---|---|
| Repeatable | You can run the same local process again | A script writes the same report twice |
| Reproducible | Another clean context can recreate the same evidence | A second maintainer gets matching artifact hashes |
| Deterministic | Same inputs produce same outputs | Sorted file manifests and stable JSON |
| Artifact | File handed to users or installers | `.whl` or `.tar.gz` distribution file |
| Provenance | Record of where something came from | Source files, metadata, environment, and review notes |

Reproducibility depends on boring details. File order, timestamps, permissions, generated metadata, line endings, platform tags, and dynamic versioning can all change outputs.

## 💻 Code Example

This script creates a fictional source tree and writes a sorted manifest of source-file hashes under `generated/month11-mental-models/`. It does not build or upload anything.

```python
from pathlib import Path
import hashlib
import json


SOURCE_FILES = {
    "pyproject.toml": """
[project]
name = "receipt-checker"
version = "2.0.0"
requires-python = ">=3.14"
""",
    "src/receipt_checker/__init__.py": '__all__ = ["normalize_total"]\n',
    "src/receipt_checker/totals.py": """
from decimal import Decimal


def normalize_total(value: str) -> Decimal:
    return Decimal(value).quantize(Decimal("0.01"))
""",
}


def write_demo_source(root: Path) -> None:
    for relative_path, content in SOURCE_FILES.items():
        path = root / relative_path
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content.strip() + "\n", encoding="utf-8")


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as file:
        for chunk in iter(lambda: file.read(8192), b""):
            digest.update(chunk)
    return digest.hexdigest()


def source_manifest(root: Path) -> list[dict[str, str]]:
    files = sorted(path for path in root.rglob("*") if path.is_file())
    return [
        {
            "path": path.relative_to(root).as_posix(),
            "sha256": sha256_file(path),
        }
        for path in files
    ]


def main() -> None:
    root = Path("generated/month11-mental-models/source")
    report = Path("generated/month11-mental-models/source-manifest.json")
    write_demo_source(root)
    manifest = source_manifest(root)
    report.parent.mkdir(parents=True, exist_ok=True)
    report.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"Wrote {report}")


if __name__ == "__main__":
    main()
```

The manifest is useful because it names every source input and records each hash. A reviewer can compare two manifests without guessing whether the same files were used.

## ⚠️ Common Mistakes

- Calling a build reproducible because it succeeded twice on the same laptop.
- Comparing only file names instead of content hashes.
- Forgetting that generated files can change without obvious source edits.
- Treating matching hashes as proof that the package is useful or secure.
- Hiding environment details such as Python version, build backend, or platform.

## 💡 Reminder

Reproducibility starts before the build. If you cannot name the inputs, you cannot seriously compare the outputs.

## 🧼 Clean-Code Lens

- Sort files before writing manifests so reports stay stable.
- Hash bytes, not decoded text, when comparing artifact content.
- Keep manifest creation separate from printing and file writing.
- Store generated evidence under predictable local folders.
- Make reports explicit about what they do not prove.

## 🧪 Practice Tasks

1. Add a `README.md` source file and explain why its hash belongs in the manifest.
2. Change one line in `totals.py` and compare the new manifest to the old one.
3. Add a generated file outside `src/` and decide whether the manifest should include it.
4. Write a short review note explaining what a source manifest can and cannot prove.
5. Add a field called `reviewed_by` to the JSON output without changing hash behavior.

## ✅ Knowledge Check

1. What is the difference between repeatable and reproducible?
2. Why should the script sort paths before writing the manifest?
3. Why does the example hash bytes instead of text strings?
4. What does a matching source manifest fail to prove?
5. Why should generated evidence live under a predictable local folder?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: same local run, independent confirmation, evidence
END

QUESTION 2
BEGIN
  CONSIDER: stable order, readable diffs, deterministic report
END

QUESTION 3
BEGIN
  CONSIDER: exact content, encoding independence, artifact comparison
END

QUESTION 4
BEGIN
  CONSIDER: correctness, safety, approval, usefulness
END

QUESTION 5
BEGIN
  CONSIDER: cleanup, audit trail, no private paths
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: hashlib](https://docs.python.org/3.14/library/hashlib.html)
- [Official Python 3.14 documentation: pathlib](https://docs.python.org/3.14/library/pathlib.html)
- [Official Python 3.14 documentation: json](https://docs.python.org/3.14/library/json.html)
- [Python Packaging User Guide: Package formats](https://packaging.python.org/en/latest/discussions/package-formats/)
- [Python Packaging User Guide: Source distribution format](https://packaging.python.org/en/latest/specifications/source-distribution-format/)

## 🧭 Takeaways

- Reproducible build thinking connects source, environment, artifacts, and review evidence.
- Hashes help compare content, but they do not replace tests or release approval.
- Stable local reports are the first step toward professional release trust.
