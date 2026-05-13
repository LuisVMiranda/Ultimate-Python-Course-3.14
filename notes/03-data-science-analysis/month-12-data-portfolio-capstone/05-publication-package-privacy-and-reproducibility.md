# Publication Package, Privacy, And Reproducibility

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Define which files belong in a public data portfolio package.
- Write a reproducibility manifest with hashes, counts, and contract versions.
- Use content fingerprints to make reruns auditable.
- Block private-looking columns before publishing artifacts.
- Explain what a reviewer should inspect before trusting the project.

## 🧠 Layman Explanation

Publishing a data project is like handing someone a sealed evidence folder. The folder should include the report, the evidence, the rules used to build it, and enough metadata to know whether it can be rebuilt.

It should not include personal details, raw private records, or mystery files that nobody can explain.

> Key mental model: a publishable portfolio package is small, reproducible, and safe to inspect.

## 🌍 Why This Matters

A hiring manager may not rerun every line of code, but the package should show that rerunning is possible. Reproducibility metadata signals that you understand professional accountability.

Privacy also matters even with synthetic data. If learners practice publishing names, emails, comments, or row-level sensitive fields, they build habits that can become dangerous at work.

## 📚 Concept Walkthrough

| Artifact | Purpose | Publishable? |
|---|---|---|
| Markdown report | Human-readable findings | Yes, after privacy review |
| JSON manifest | Evidence, hashes, and contract version | Yes, if aggregate-only |
| Prepared CSV | Analysis-ready rows | Maybe, only if synthetic and safe |
| Raw data | Original source records | Usually no for real work |
| Tests | Verification evidence | Yes |
| Private notes | Names, comments, confidential details | No |

The manifest is not a replacement for tests. It is a compact record of what the pipeline read, produced, and assumed.

## 💻 Code Example

```python
from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, dataclass
from pathlib import Path


PRIVATE_HINTS = ("name", "email", "phone", "address", "comment")


@dataclass(frozen=True)
class Manifest:
    contract_version: str
    source_file: str
    source_sha256: str
    source_rows: int
    report_file: str
    evidence_file: str
    publishable: bool
    limitation: str


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as file:
        for chunk in iter(lambda: file.read(8192), b""):
            digest.update(chunk)
    return digest.hexdigest()


def has_private_columns(columns: list[str]) -> bool:
    lowered_columns = [column.lower() for column in columns]
    return any(
        hint in column
        for column in lowered_columns
        for hint in PRIVATE_HINTS
    )


def write_manifest(manifest: Manifest, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(asdict(manifest), indent=2, sort_keys=True) + "\n", encoding="utf-8")


workspace = Path(".verification-temp") / "manifest-demo"
workspace.mkdir(parents=True, exist_ok=True)
source = workspace / "accounts.csv"
source.write_text("account_id,segment,monthly_revenue\nA-100,Enterprise,1400\n", encoding="utf-8")

columns = ["account_id", "segment", "monthly_revenue"]
manifest = Manifest(
    contract_version="portfolio-analysis-v1",
    source_file=source.name,
    source_sha256=sha256_file(source),
    source_rows=1,
    report_file="portfolio-report.md",
    evidence_file="evidence.json",
    publishable=not has_private_columns(columns),
    limitation="Synthetic one-row demo only; real analysis needs larger aggregate evidence.",
)

write_manifest(manifest, workspace / "manifest.json")
print((workspace / "manifest.json").read_text(encoding="utf-8"))
```

Hashes do not prove the analysis is correct. They prove which file was used. That matters when a project is rerun later and the input has changed.

## ⚠️ Common Mistakes

- Publishing every generated file without deciding whether it is safe.
- Saving a report without saving the evidence used to write it.
- Forgetting to record the input file version or hash.
- Treating synthetic data as an excuse to practice unsafe publication habits.
- Writing a manifest that has metadata but no limitation.

## 💡 Reminder

The public package should help a reviewer answer: what was analyzed, what was generated, what was assumed, and what should not be overclaimed?

## 🧼 Clean-Code Lens

- Store manifest data in a dataclass.
- Hash files in chunks so the function scales beyond tiny examples.
- Keep privacy checks explicit and easy to expand.
- Write JSON with stable sorting and indentation for review.
- Treat `publishable=True` as a conclusion earned by checks, not a default.

## 🧪 Practice Tasks

1. Add a `created_at_utc` field to the manifest.
2. Add `python_version` to the manifest.
3. Reject publication when private-looking columns are present.
4. Add a list of generated artifact filenames.
5. Write a reviewer checklist for the final package.

## ✅ Knowledge Check

1. What does a file hash prove?
2. Why should a manifest include a contract version?
3. Which artifacts are usually safe to publish?
4. Why should privacy checks run before writing public files?
5. What should a reviewer learn from the limitation field?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: hash identity, contract version, safe artifacts, privacy gate, limitation
  WATCH: manifest metadata supports review but does not replace tests
END

PRACTICE
BEGIN
  ADD: timestamp, Python version, artifact list, reviewer checklist
  BLOCK: private columns before public package creation
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: hashlib](https://docs.python.org/3.14/library/hashlib.html)
- [Official Python 3.14 documentation: json](https://docs.python.org/3.14/library/json.html)
- [Official Python 3.14 documentation: pathlib](https://docs.python.org/3.14/library/pathlib.html)

## 🧭 Takeaways

- A portfolio package should include report, evidence, manifest, and tests.
- Hashes make reruns auditable by identifying exact input content.
- Publication safety requires active checks, not trust.
