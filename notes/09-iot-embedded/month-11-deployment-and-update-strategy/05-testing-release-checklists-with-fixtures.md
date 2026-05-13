# Testing Release Checklists with Fixtures

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why release-checklist logic needs automated tests.
- Build local fixture files for valid and invalid release scenarios.
- Test manifest validation and package hash checks without hardware or network access.
- Keep test output deterministic and privacy-safe.

## 🧠 Layman Explanation

A release checklist is only useful if it catches mistakes every time. Tests are practice drills: you create safe fake release files, run the checklist against them, and make sure the checklist says yes and no in the right places.

> Key mental model: release tests prove the checklist behavior, not the safety of a real fleet.

## 🌍 Why This Matters

Deployment mistakes are expensive. A checklist that is never tested can quietly become theater: it looks serious, but it may not catch missing rollback notes, bad hashes, unsafe rollout sizes, or sensitive fields. Local fixtures let you test those cases repeatedly.

| Fixture | What it teaches |
|---|---|
| Valid manifest | Happy path with expected metadata |
| Bad hash manifest | Integrity failure |
| Sensitive-key manifest | Privacy and secret hygiene |
| Large rollout manifest | Blast-radius protection |
| Missing rollback manifest | Recovery planning |

## 📚 Concept Walkthrough

Python's `unittest` works well for this course because it is built into the standard library. A fixture is test data prepared for a specific scenario. For filesystem-heavy tests, create a local workspace folder, write only fake data, and avoid deleting anything outside that boundary.

The checklist should be designed for testing. That means the core functions should accept paths and dictionaries instead of reading global locations. The capstone will use this pattern to create deterministic package files and manifests during tests.

## 💻 Code Example

```python
import hashlib
import json
import unittest
import zipfile
from pathlib import Path


def make_demo_package(path: Path) -> str:
    path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(path, "w") as archive:
        archive.writestr("app/main.py", "print('local demo only')\n")
        archive.writestr("release-notes.txt", "No hardware access.\n")
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_manifest(path: Path, sha256: str, rollout_percent: int = 5) -> Path:
    data = {
        "version": "2.3.0",
        "target_model": "sim-sensor-v1",
        "minimum_python": "3.14",
        "package_file": "packages/sensor-release.zip",
        "sha256": sha256,
        "rollout_percent": rollout_percent,
        "rollback_version": "2.2.1",
    }
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2), encoding="utf-8")
    return path


class FixtureShapeTests(unittest.TestCase):
    def test_fixture_package_hash_is_stable_for_test_run(self) -> None:
        root = Path(".verification-temp/month11-fixture-shape")
        package_path = root / "packages" / "sensor-release.zip"
        first_hash = make_demo_package(package_path)
        second_hash = hashlib.sha256(package_path.read_bytes()).hexdigest()
        self.assertEqual(first_hash, second_hash)

    def test_manifest_fixture_uses_relative_package_path(self) -> None:
        root = Path(".verification-temp/month11-fixture-shape")
        package_hash = make_demo_package(root / "packages" / "sensor-release.zip")
        manifest_path = write_manifest(root / "manifest.json", package_hash)
        data = json.loads(manifest_path.read_text(encoding="utf-8"))
        self.assertEqual(data["package_file"], "packages/sensor-release.zip")
        self.assertFalse(Path(data["package_file"]).is_absolute())


if __name__ == "__main__":
    unittest.main()
```

This lesson's tests only check fixture shape. The capstone will connect fixtures to the release checklist itself.

## ⚠️ Common Mistakes

- Testing only the valid release and never testing rejection cases.
- Reusing real customer, device, host, or credential data as fixtures.
- Writing tests that depend on the current date, network, hardware, or machine-specific paths.
- Letting tests modify directories outside the lesson workspace.
- Printing sensitive fixture contents into reports.

## 💡 Reminder

Good checklist tests include one success path and several intentional failure paths.

## 🧼 Clean-Code Lens

- Use helper functions to create fixtures consistently.
- Keep fixture paths inside a known local folder.
- Test behavior and boundary rules, not implementation trivia.
- Avoid live services and hardware in beginner release tests.

## 🧪 Practice Tasks

1. Add a fixture with a missing `rollback_version`.
2. Add a fixture with a rollout percentage of `100`.
3. Add a fixture containing a sensitive-looking `token` key and expect rejection.
4. Write a test plan table with at least six release-checklist scenarios.

## ✅ Knowledge Check

1. What is a fixture in testing?
2. Why should release-checklist tests include invalid manifests?
3. Why should tests avoid real device identifiers and credentials?
4. Why is deterministic local file output useful?
5. What does a passing fixture test not prove?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: prepared test data, rejection cases, privacy, repeatability, simulation boundary
  WATCH: claiming local tests approve production deployment
END

PRACTICE
BEGIN
  CONSIDER: rollback missing, large rollout, token key, scenario table
  WATCH: real credentials, exact locations, networks, hardware, or broad cleanup
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: unittest](https://docs.python.org/3.14/library/unittest.html)
- [Official Python 3.14 documentation: pathlib](https://docs.python.org/3.14/library/pathlib.html)
- [Official Python 3.14 documentation: json](https://docs.python.org/3.14/library/json.html)
- [Official Python 3.14 documentation: zipfile](https://docs.python.org/3.14/library/zipfile.html)

## 🧭 Takeaways

- Release checklist logic deserves tests because deployment errors are high-impact.
- Fixtures should be fake, local, deterministic, and privacy-safe.
- A passing test suite proves checklist behavior, not real fleet readiness.
