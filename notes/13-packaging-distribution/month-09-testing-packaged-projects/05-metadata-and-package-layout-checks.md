# Metadata And Package-Layout Checks

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Review package metadata fields that affect testing and release confidence.
- Check package-layout evidence for common missing-file risks.
- Explain why metadata and package contents must agree with tests.
- Write deterministic local checks for package readiness evidence.

## 🧠 Layman Explanation

Package metadata is the label on the box. Package layout is what actually goes into the box. Tests should compare both. A beautiful label cannot fix missing code, and working code cannot help users if the package metadata points to the wrong thing.

> Key mental model: package tests should check both the promise and the contents.

This lesson uses local dictionaries and file lists. It does not build wheels, inspect real archives, install packages, or contact package indexes.

## 🌍 Why This Matters

Teams often discover packaging problems late: missing `requires-python`, wrong entry-point target, missing package data, undocumented import package, or examples that use a module not included in the distribution. Metadata and layout checks make those risks visible before release.

These checks also support security and privacy. A package layout review should reject private files, credential names, and local machine paths before artifacts are shared.

## 📚 Concept Walkthrough

| Evidence | What To Check | Why It Matters |
|---|---|---|
| `requires-python` | Present and compatible | Communicates supported Python versions |
| Entry points | Target import package exists | Prevents broken commands |
| Import packages | Listed in package files | Prevents README import failures |
| Package data | Expected files included | Prevents runtime missing-file bugs |
| Forbidden files | `.env`, tokens, private paths absent | Protects privacy and trust |
| Test evidence | Unit, CLI, metadata checks recorded | Makes readiness auditable |

## 💻 Code Example

This example reviews simplified package metadata and layout evidence for a fictional project.

```python
from dataclasses import dataclass


FORBIDDEN_FILE_PARTS = (".env", "token", "password", "private", "customer")


@dataclass(frozen=True)
class PackageLayoutEvidence:
    metadata: dict[str, object]
    package_files: tuple[str, ...]
    documented_imports: tuple[str, ...]
    expected_data_files: tuple[str, ...]
    test_evidence: tuple[str, ...]


def target_module(entry_point: str) -> str:
    return entry_point.split(":", 1)[0].strip()


def package_root_from_module(module_name: str) -> str:
    return module_name.split(".", 1)[0]


def review_metadata_and_layout(evidence: PackageLayoutEvidence) -> list[str]:
    issues: list[str] = []
    metadata = evidence.metadata
    files = set(evidence.package_files)

    if not isinstance(metadata.get("requires-python"), str):
        issues.append("requires-python metadata is missing")

    entry_points = metadata.get("entry-points", {})
    if isinstance(entry_points, dict):
        for command, target in entry_points.items():
            if not isinstance(target, str) or ":" not in target:
                issues.append(f"{command} entry point must use module:function shape")
                continue
            module_root = package_root_from_module(target_module(target))
            if not any(path.startswith(f"src/{module_root}/") for path in files):
                issues.append(f"{command} entry point targets missing package {module_root}")

    for import_name in evidence.documented_imports:
        package_root = package_root_from_module(import_name)
        if not any(path.startswith(f"src/{package_root}/") for path in files):
            issues.append(f"Documented import {import_name} is missing from package files")

    for data_file in evidence.expected_data_files:
        if data_file not in files:
            issues.append(f"Expected package data file is missing: {data_file}")

    for path in files:
        lowered = path.lower()
        if any(part in lowered for part in FORBIDDEN_FILE_PARTS):
            issues.append(f"Forbidden file marker found: {path}")

    required_evidence = {"unit-tests", "cli-callable-tests", "metadata-checks"}
    missing_evidence = required_evidence - set(evidence.test_evidence)
    for item in sorted(missing_evidence):
        issues.append(f"Missing test evidence: {item}")

    return issues


if __name__ == "__main__":
    demo = PackageLayoutEvidence(
        metadata={
            "name": "ledger-tools",
            "requires-python": ">=3.14",
            "entry-points": {"ledger-tools": "ledger_tools.cli:main"},
        },
        package_files=(
            "src/ledger_tools/__init__.py",
            "src/ledger_tools/cli.py",
            "src/ledger_tools/templates/report.txt",
        ),
        documented_imports=("ledger_tools",),
        expected_data_files=("src/ledger_tools/templates/report.txt",),
        test_evidence=("unit-tests", "cli-callable-tests"),
    )

    for issue in review_metadata_and_layout(demo):
        print(issue)
```

The example reports missing metadata-check evidence. It would also flag missing package data, invalid entry-point targets, or forbidden file markers.

## ⚠️ Common Mistakes

- Checking metadata without checking whether target files exist.
- Checking files without checking whether metadata points to them correctly.
- Forgetting package data such as templates, default configs, or schemas.
- Including `.env` files or private examples in package contents.
- Treating metadata review as a replacement for clean install testing.

## 💡 Reminder

Package layout checks protect users from missing files and protect maintainers from releasing private material.

## 🧼 Clean-Code Lens

- Keep metadata parsing separate from layout review.
- Use explicit expected data-file lists.
- Check entry-point target shape before checking target existence.
- Scan file names for private markers before artifacts leave the workspace.
- Record test evidence as named gates, not vague prose.

## 🧪 Practice Tasks

1. Add `metadata-checks` to the test evidence and predict the output.
2. Remove `src/ledger_tools/cli.py` and explain whether this checker catches it.
3. Add `src/ledger_tools/.env` and predict the finding.
4. Add a second documented import named `ledger_tools.reports`.
5. Write one check this simplified file-list review still cannot prove.

## ✅ Knowledge Check

1. Why should package tests check metadata and package files together?
2. What does `requires-python` communicate?
3. Why does an entry point need a `module:function` target?
4. Why should package data files be reviewed?
5. Why are private markers part of package testing?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: release promise, included contents, user behavior
END

QUESTION 2
BEGIN
  CONSIDER: supported interpreter versions, installer and user expectations
END

QUESTION 3
BEGIN
  CONSIDER: loadable callable, command wrapper, module target
END

QUESTION 4
BEGIN
  CONSIDER: templates, schemas, configs, runtime missing files
END

QUESTION 5
BEGIN
  CONSIDER: secrets, credentials, customer data, public artifacts
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: importlib.metadata](https://docs.python.org/3.14/library/importlib.metadata.html)
- [Official Python 3.14 documentation: pathlib](https://docs.python.org/3.14/library/pathlib.html)
- [Python Packaging User Guide: pyproject.toml specification](https://packaging.python.org/en/latest/specifications/pyproject-toml/)
- [Python Packaging User Guide: Entry points specification](https://packaging.python.org/en/latest/specifications/entry-points/)
- [Python Packaging User Guide: src layout vs flat layout](https://packaging.python.org/en/latest/discussions/src-layout-vs-flat-layout/)

## 🧭 Takeaways

- Metadata is the package promise; layout is the package content.
- Package tests should verify names, entry points, expected files, forbidden files, and test evidence.
- Passing metadata and layout checks means "ready for deeper verification," not "ready to publish."
