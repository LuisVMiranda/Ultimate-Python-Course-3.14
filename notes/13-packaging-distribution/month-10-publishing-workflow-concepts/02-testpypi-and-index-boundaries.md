# TestPyPI And Index Boundaries

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain what TestPyPI is and why it is separate from PyPI.
- Identify index-boundary risks before a publish rehearsal.
- Create a local report that classifies a fictional index target.
- Explain why this lesson does not contact package indexes.

## 🧠 Layman Explanation

TestPyPI is a practice store. It lets maintainers rehearse the packaging flow without changing the real store that users install from. A rehearsal store is helpful, but it has different accounts, different projects, and different reliability expectations.

> Key mental model: TestPyPI is a rehearsal environment, not a safety certificate.

This lesson treats index URLs and commands as text. The code does not install anything, upload anything, download anything, authenticate, or contact TestPyPI or PyPI.

## 🌍 Why This Matters

A package maintainer must know exactly which index a workflow targets. Accidentally pointing a rehearsal step at PyPI can publish too early. Accidentally testing installation with mixed indexes can hide dependency problems because some packages come from one index and some come from another.

Professional release notes should state which environment was rehearsed, what was checked, and which production gates still remain.

## 📚 Concept Walkthrough

| Index Concept | Plain Meaning | Professional Risk |
|---|---|---|
| PyPI | Production public package index | Real users may install from it |
| TestPyPI | Separate test package index | Useful rehearsal, but separate accounts and data |
| Index URL | Package source address | Wrong URL can target the wrong environment |
| Extra index | Secondary package source | Can hide dependency gaps during testing |
| Dry-run report | Local review artifact | Useful evidence, but not an upload |

## 💻 Code Example

Run this script from a practice folder. It writes a local index-boundary report under `generated/month10-index-boundaries/`.

```python
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import urlparse
import argparse
import json


@dataclass(frozen=True)
class IndexTarget:
    name: str
    upload_url: str
    install_url: str
    allows_extra_index: bool
    intended_for_production: bool


TARGETS = (
    IndexTarget(
        name="testpypi-rehearsal",
        upload_url="https://test.pypi.org/legacy/",
        install_url="https://test.pypi.org/simple/",
        allows_extra_index=False,
        intended_for_production=False,
    ),
    IndexTarget(
        name="pypi-production",
        upload_url="https://upload.pypi.org/legacy/",
        install_url="https://pypi.org/simple/",
        allows_extra_index=False,
        intended_for_production=True,
    ),
)


def hostname(url: str) -> str:
    parsed = urlparse(url)
    return parsed.netloc.lower()


def classify_index(target: IndexTarget) -> dict[str, object]:
    upload_host = hostname(target.upload_url)
    install_host = hostname(target.install_url)
    issues: list[str] = []

    if not upload_host or not install_host:
        issues.append("Index URLs must include hosts")
    if target.allows_extra_index:
        issues.append("Extra index use must be justified before rehearsal")
    if target.name.startswith("test") and "test.pypi.org" not in {upload_host, install_host}:
        issues.append("Test target does not consistently point at TestPyPI")
    if target.intended_for_production and "test.pypi.org" in {upload_host, install_host}:
        issues.append("Production target points at TestPyPI")

    return {
        "name": target.name,
        "upload_host": upload_host,
        "install_host": install_host,
        "environment": "production" if target.intended_for_production else "rehearsal",
        "issues": issues,
        "safe_for_local_dry_run_discussion": not issues,
    }


def build_boundary_report(targets: tuple[IndexTarget, ...]) -> dict[str, object]:
    entries = [classify_index(target) for target in targets]
    return {
        "entries": entries,
        "all_targets_clear": all(not entry["issues"] for entry in entries),
        "network_calls_performed": False,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Create a local index-boundary report.")
    parser.add_argument("--output", default="generated/month10-index-boundaries/report.json")
    args = parser.parse_args()

    report = build_boundary_report(TARGETS)
    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"Wrote {output_path}")
    return 0 if report["all_targets_clear"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
```

Notice that the script only parses URLs. It does not verify accounts, package names, credentials, availability, or upload permissions.

## ⚠️ Common Mistakes

- Assuming TestPyPI uses the same account or project records as PyPI.
- Treating a TestPyPI upload as proof that the production release is approved.
- Mixing `--index-url` and `--extra-index-url` without documenting why.
- Copying a production upload command into a practice note.
- Forgetting that dependency resolution can differ when indexes are mixed.

## 💡 Reminder

Always name the target index before any release rehearsal. "The index" is not precise enough for publishing work.

## 🧼 Clean-Code Lens

- Parse URLs with `urllib.parse` instead of hand-splitting strings.
- Treat commands as data when teaching release planning.
- Keep production and rehearsal targets explicit.
- Report whether network calls happened.
- Block ambiguous index configuration before deeper release steps.

## 🧪 Practice Tasks

1. Add a target with an empty upload URL and predict the issue.
2. Change the rehearsal install URL to PyPI and explain why that matters.
3. Add an `allows_extra_index=True` target and write a justification.
4. Add a field named `requires_separate_account` for TestPyPI.
5. Write a short note that explains why no network calls happen in this lesson.

## ✅ Knowledge Check

1. What is the main purpose of TestPyPI?
2. Why should production and rehearsal targets be named explicitly?
3. Why can an extra index make testing less clear?
4. What does the script prove?
5. What does the script not prove?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: rehearsal, separate index, lower production risk
END

QUESTION 2
BEGIN
  CONSIDER: wrong target, accidental release, audit trail
END

QUESTION 3
BEGIN
  CONSIDER: mixed sources, hidden dependency gap, reproducibility
END

QUESTION 4
BEGIN
  CONSIDER: URL classification, local report, no network
END

QUESTION 5
BEGIN
  CONSIDER: accounts, permissions, package existence, upload success
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: urllib.parse](https://docs.python.org/3.14/library/urllib.parse.html)
- [Official Python 3.14 documentation: argparse](https://docs.python.org/3.14/library/argparse.html)
- [Python Packaging User Guide: Using TestPyPI](https://packaging.python.org/en/latest/guides/using-testpypi/)
- [Python Packaging User Guide: Packaging Python Projects](https://packaging.python.org/en/latest/tutorials/packaging-projects/)

## 🧭 Takeaways

- TestPyPI is useful because it is separate from PyPI.
- Separate does not mean identical, approved, or production-safe.
- Index boundaries should be reviewed as release evidence before any upload workflow is armed.
