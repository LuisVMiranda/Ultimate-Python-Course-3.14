# Extension and Dependency Compatibility

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why C extensions matter for free-threaded Python adoption.
- Build a local dependency-risk review without importing unknown packages.
- Separate pure-Python, binary-extension, and unknown dependency categories.
- Document compatibility uncertainty honestly.

## 🧠 Layman Explanation

A Python project is rarely only your own code. It is more like a team project where some teammates are Python files and others are compiled extensions written in C, C++, Rust, or another lower-level language. Free-threaded Python asks whether every teammate knows how to work safely when several threads run at the same time.

> Key mental model: your project is only as free-threaded-ready as its riskiest shared code path.

## 🌍 Why This Matters

Many popular packages include compiled extension modules for speed. Some are ready for free-threaded Python, some are becoming ready, and some may temporarily re-enable the GIL when imported. A production team should check package documentation, wheel availability, issue trackers, release notes, and test results before changing runtime mode.

| Dependency Type | Example Risk | Review Action |
|---|---|---|
| Pure Python | Hidden shared globals or unsafe caches. | Audit source and tests. |
| Binary extension | Extension may not support free-threaded execution. | Check official package docs and wheel support. |
| Unknown | Metadata is incomplete or stale. | Mark as needs investigation. |
| Optional acceleration | Project works without extension but slower. | Test both paths if possible. |

## 📚 Concept Walkthrough

A safe beginner compatibility tool should not import every dependency just to inspect it. Importing packages can run code, change process state, connect to services, or print warnings. Start with declared metadata and a human-maintained review table. Then verify important dependencies in a controlled environment.

This lesson uses fictional dependency metadata so the pattern is safe and local.

## 💻 Code Example

This example classifies dependencies from a local list. It does not install packages, import packages, scan private folders, or call the network.

```python
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class DependencyRecord:
    name: str
    category: str
    free_threaded_status: str
    used_in_threads: bool


def classify_dependency(record: DependencyRecord) -> str:
    category = record.category.lower()
    status = record.free_threaded_status.lower()

    if not record.used_in_threads:
        return "low: not used inside threaded work"
    if status == "supported":
        return "low: documented support"
    if category == "binary-extension":
        return "high: extension compatibility must be verified"
    if status == "unknown":
        return "medium: compatibility unknown"
    return "medium: review package documentation"


def review_dependencies(records: list[DependencyRecord]) -> dict[str, str]:
    return {record.name: classify_dependency(record) for record in records}


def main() -> None:
    dependencies = [
        DependencyRecord("fictional-json-tools", "pure-python", "supported", True),
        DependencyRecord("fictional-fast-math", "binary-extension", "unknown", True),
        DependencyRecord("fictional-report-theme", "pure-python", "unknown", False),
    ]
    for name, risk in review_dependencies(dependencies).items():
        print(f"{name}: {risk}")


if __name__ == "__main__":
    main()
```

## ⚠️ Common Mistakes

- Assuming every dependency is ready because your own code uses locks.
- Importing unknown packages during a scanner run just to "see what happens."
- Treating package names as private-safe without checking whether they reveal client or internal project details.
- Ignoring optional acceleration packages that only load in production.
- Forgetting to retest after dependency upgrades.

## 💡 Reminder

Compatibility status is a claim you verify, not a guess you hope is true.

## 🧼 Clean-Code Lens

- Keep dependency records explicit and reviewable.
- Mark unknown status as unknown instead of pretending it is safe.
- Do not import or execute dependency code during a metadata-only scan.
- Keep package names fictional in public examples.
- Link official package documentation in real project reports.

## 🧪 Practice Tasks

1. Add a `review_url` field to the dependency record.
2. Reject records with blank package names.
3. Add a `critical_path` boolean that raises medium risks to high.
4. Write a report summary that counts low, medium, and high findings.
5. Explain why scanners should not import arbitrary packages by default.

## ✅ Knowledge Check

1. Why do binary extensions deserve extra review under free-threaded Python?
2. Why should unknown compatibility stay visible in a report?
3. Why is importing dependencies during a scanner risky?
4. What is an optional acceleration package?
5. Why should dependency review be repeated after upgrades?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  KEYWORDS: C API, extension support, unknown status, import side effects, optional speed path, upgrade retest
  WATCH: no network and no arbitrary imports in beginner scanner
END

PRACTICE
BEGIN
  ADD: review_url, critical_path, blank-name validation
  SUMMARIZE: low medium high counts
  EXPLAIN: metadata-first safety
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: free-threaded Python and extension modules](https://docs.python.org/3.14/howto/free-threading-python.html#the-global-interpreter-lock-in-free-threaded-python)
- [Official Python 3.14 documentation: C API extension support for free threading](https://docs.python.org/3.14/howto/free-threading-extensions.html)
- [Official Python 3.14 documentation: `importlib.metadata`](https://docs.python.org/3.14/library/importlib.metadata.html)
- [PEP 703: Backwards compatibility considerations](https://peps.python.org/pep-0703/)

## 🧭 Takeaways

- Free-threaded readiness includes your dependencies, not only your code.
- Binary extensions and optional acceleration paths need direct compatibility checks.
- Safe scanners can start from metadata and human review notes.
- Unknown status should become a visible action item.
