# Release Evidence Inventory

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Build a structured inventory of package portfolio evidence.
- Detect missing release-review files in a fictional project.
- Keep package-index, credential, and upload boundaries explicit.
- Explain why evidence inventory should be machine-readable.

## 🧠 Layman Explanation

Before a package can be reviewed, someone needs to know what evidence exists. A release evidence inventory is like a checklist on a workshop bench: it names the parts, marks what is present, and shows what still needs attention.

> Key mental model: inventory first, judgment second.

The inventory does not decide that a package is good. It gives the reviewer a clear map of the evidence they can inspect.

## 🌍 Why This Matters

Professional release work fails when evidence is scattered. A README might promise a CLI, a `pyproject.toml` might define a different name, tests might be absent, and artifact notes might live in someone's memory instead of the project.

An inventory makes the state reviewable. It also helps automation produce consistent reports without executing risky commands or touching external systems.

## 📚 Concept Walkthrough

| Inventory Item | Typical File | Reviewer Question |
|---|---|---|
| Project metadata | `pyproject.toml` | Is the package named and versioned clearly? |
| User documentation | `README.md` | Can a user understand purpose and usage? |
| License note | `LICENSE` | Is reuse policy visible? |
| Source package | `src/package_name/` | Is the code package-shaped? |
| Tests | `tests/` | Is behavior checked? |
| Artifact notes | `release/artifacts.json` | Were release files reviewed? |
| Reproducibility notes | `release/reproducibility.json` | Are build inputs recorded? |
| Boundary note | `release/boundaries.json` | Are upload and credential limits explicit? |

## 💻 Code Example

This example creates a fictional inventory from declared file paths. It does not scan private folders or contact external services.

```python
from pathlib import PurePosixPath
import json


REQUIRED_EVIDENCE = {
    "metadata": "pyproject.toml",
    "readme": "README.md",
    "license": "LICENSE",
    "source": "src/ticket_notes/__init__.py",
    "tests": "tests/test_formatting.py",
    "artifact_notes": "release/artifacts.json",
    "reproducibility_notes": "release/reproducibility.json",
    "boundary_note": "release/boundaries.json",
}


def normalize_path(value: str) -> str:
    path = PurePosixPath(value)
    if path.is_absolute() or ".." in path.parts:
        raise ValueError(f"Unsafe inventory path: {value}")
    return path.as_posix()


def build_inventory(existing_paths: set[str]) -> dict[str, object]:
    normalized = {normalize_path(path) for path in existing_paths}
    evidence = {
        name: {"path": path, "present": path in normalized}
        for name, path in REQUIRED_EVIDENCE.items()
    }
    missing = [name for name, item in evidence.items() if not item["present"]]
    return {
        "evidence": evidence,
        "missing": missing,
        "package_index_contacted": False,
        "credentials_read": False,
        "upload_attempted": False,
    }


demo_paths = {
    "pyproject.toml",
    "README.md",
    "LICENSE",
    "src/ticket_notes/__init__.py",
    "tests/test_formatting.py",
    "release/boundaries.json",
}

print(json.dumps(build_inventory(demo_paths), indent=2))
```

The report is intentionally plain JSON. A later review step can read it, turn missing evidence into blockers, and keep release boundaries visible.

## ⚠️ Common Mistakes

- Mixing inventory with final approval.
- Accepting absolute paths or `..` paths in generated evidence.
- Recording credentials or private indexes as evidence.
- Forgetting license, tests, or reproducibility notes.
- Writing only prose when structured data would be easier to verify.

## 💡 Reminder

An inventory tells reviewers what exists. It should not pretend that every listed item is correct.

## 🧼 Clean-Code Lens

- Keep required evidence in one constant.
- Validate paths before reporting them.
- Separate path normalization from evidence scoring.
- Use booleans for negative release actions such as `upload_attempted`.
- Prefer structured output when later lessons will test the result.

## 🧪 Practice Tasks

1. Add a required file for a changelog.
2. Add a warning for optional screenshots or demo output.
3. Make the inventory reject paths containing `.env`.
4. Explain why `release/boundaries.json` matters.
5. Convert the missing list into human-readable blocker messages.

## ✅ Knowledge Check

1. Why does inventory happen before final judgment?
2. Why are absolute paths unsafe in a portable portfolio?
3. What release boundary flags appear in the example?
4. Why is `tests/` part of packaging evidence?
5. Why is JSON useful for this kind of report?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: evidence map, missing items, later review
END

QUESTION 2
BEGIN
  CONSIDER: private machine, portability, path safety
END

QUESTION 3
BEGIN
  CONSIDER: package index, credentials, upload
END

QUESTION 4
BEGIN
  CONSIDER: behavior evidence, regression risk, user trust
END

QUESTION 5
BEGIN
  CONSIDER: deterministic checks, machine-readable report
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: pathlib](https://docs.python.org/3.14/library/pathlib.html)
- [Official Python 3.14 documentation: json](https://docs.python.org/3.14/library/json.html)
- [Python Packaging User Guide: Packaging Python Projects](https://packaging.python.org/en/latest/tutorials/packaging-projects/)
- [Python Packaging User Guide: Package formats](https://packaging.python.org/en/latest/discussions/package-formats/)

## 🧭 Takeaways

- A release evidence inventory is a map, not a verdict.
- Safe path handling matters even in local training projects.
- Structured inventory makes portfolio checks repeatable and reviewable.
