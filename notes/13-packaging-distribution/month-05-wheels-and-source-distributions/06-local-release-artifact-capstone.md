# Local Release Artifact Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Create controlled demo wheel and sdist artifacts for a fictional package.
- Inspect artifact contents without extracting untrusted paths.
- Produce a local release-readiness report.
- Explain what still needs a real build and clean install test.

## 🧠 Layman Explanation

This capstone is a release rehearsal. You are not publishing a package. You are building the habit of opening the box, reading the labels, checking for unsafe contents, and writing down whether the package is ready for the next gate.

> Key mental model: a release is a chain of evidence, and artifact review is one link in that chain.

The capstone creates small demo artifacts so the review code has something real to inspect. In a production project, a build tool would create these files from the source tree.

## 🌍 Why This Matters

Employers value developers who can ship responsibly. That means you can explain what an artifact contains, how it was checked, what risks remain, and which step comes next. A local report also helps teammates review the release without rerunning every step immediately.

## 📚 Concept Walkthrough

| Capstone Piece | Purpose | Professional Habit |
|---|---|---|
| Demo artifacts | Controlled files for practice | Learn inspection safely |
| Member safety check | Rejects dangerous archive paths | Treat archives as untrusted input |
| Metadata check | Confirms name and version signals | Keep releases traceable |
| Forbidden-name scan | Finds private file patterns | Protect secrets and local context |
| Report file | Captures evidence | Make release decisions reviewable |

## 💻 Code Example

Run this script from the repository root or a practice folder. It writes demo artifacts and a report under `generated/month05-release-capstone/`.

```python
from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from zipfile import ZipFile
import argparse
import io
import json
import tarfile
import unittest


FORBIDDEN_MARKERS = (".env", "secret", "token", "private-index")


@dataclass(frozen=True)
class ArtifactReport:
    artifact: str
    kind: str
    has_metadata: bool
    unsafe_members: tuple[str, ...]
    forbidden_members: tuple[str, ...]


def safe_member(name: str) -> bool:
    path = PurePosixPath(name)
    return not path.is_absolute() and ".." not in path.parts


def forbidden_member(name: str) -> bool:
    lowered = name.lower()
    return any(marker in lowered for marker in FORBIDDEN_MARKERS)


def add_tar_text(archive: tarfile.TarFile, name: str, text: str) -> None:
    data = text.encode("utf-8")
    info = tarfile.TarInfo(name)
    info.size = len(data)
    archive.addfile(info, io.BytesIO(data))


def create_demo_artifacts(output_dir: Path) -> tuple[Path, Path]:
    output_dir.mkdir(parents=True, exist_ok=True)
    wheel = output_dir / "ledger_tools-0.1.0-py3-none-any.whl"
    sdist = output_dir / "ledger_tools-0.1.0.tar.gz"

    with ZipFile(wheel, "w") as archive:
        archive.writestr("ledger_tools/__init__.py", "__version__ = '0.1.0'\n")
        archive.writestr("ledger_tools/reports.py", "def render(): return 'ok'\n")
        archive.writestr("ledger_tools-0.1.0.dist-info/METADATA", "Name: ledger-tools\nVersion: 0.1.0\n")
        archive.writestr("ledger_tools-0.1.0.dist-info/WHEEL", "Wheel-Version: 1.0\nRoot-Is-Purelib: true\n")

    root = "ledger_tools-0.1.0"
    with tarfile.open(sdist, "w:gz") as archive:
        add_tar_text(archive, f"{root}/pyproject.toml", "[project]\nname = 'ledger-tools'\nversion = '0.1.0'\n")
        add_tar_text(archive, f"{root}/PKG-INFO", "Name: ledger-tools\nVersion: 0.1.0\n")
        add_tar_text(archive, f"{root}/src/ledger_tools/__init__.py", "__version__ = '0.1.0'\n")
        add_tar_text(archive, f"{root}/README.md", "# Ledger Tools\n")

    return wheel, sdist


def inspect_wheel(path: Path) -> ArtifactReport:
    with ZipFile(path) as archive:
        names = archive.namelist()

    return ArtifactReport(
        artifact=path.name,
        kind="wheel",
        has_metadata=any(name.endswith(".dist-info/METADATA") for name in names),
        unsafe_members=tuple(name for name in names if not safe_member(name)),
        forbidden_members=tuple(name for name in names if forbidden_member(name)),
    )


def inspect_sdist(path: Path) -> ArtifactReport:
    with tarfile.open(path, "r:gz") as archive:
        names = archive.getnames()

    return ArtifactReport(
        artifact=path.name,
        kind="sdist",
        has_metadata=any(name.endswith("/PKG-INFO") for name in names),
        unsafe_members=tuple(name for name in names if not safe_member(name)),
        forbidden_members=tuple(name for name in names if forbidden_member(name)),
    )


def report_to_dict(report: ArtifactReport) -> dict[str, object]:
    return {
        "artifact": report.artifact,
        "kind": report.kind,
        "has_metadata": report.has_metadata,
        "unsafe_members": list(report.unsafe_members),
        "forbidden_members": list(report.forbidden_members),
        "ready_for_install_test": (
            report.has_metadata
            and not report.unsafe_members
            and not report.forbidden_members
        ),
    }


def run_review(output_dir: Path) -> Path:
    wheel, sdist = create_demo_artifacts(output_dir)
    reports = [inspect_wheel(wheel), inspect_sdist(sdist)]
    report_path = output_dir / "artifact-review.json"
    report_path.write_text(
        json.dumps([report_to_dict(report) for report in reports], indent=2),
        encoding="utf-8",
    )
    return report_path


class ArtifactCapstoneTests(unittest.TestCase):
    def test_safe_member_rejects_traversal(self) -> None:
        self.assertFalse(safe_member("../outside.txt"))
        self.assertTrue(safe_member("package/module.py"))

    def test_forbidden_member_detects_private_names(self) -> None:
        self.assertTrue(forbidden_member("project/.env"))
        self.assertFalse(forbidden_member("project/README.md"))

    def test_report_marks_clean_artifact_ready(self) -> None:
        report = ArtifactReport("demo.whl", "wheel", True, (), ())
        self.assertTrue(report_to_dict(report)["ready_for_install_test"])


def main() -> int:
    parser = argparse.ArgumentParser(description="Review local demo release artifacts.")
    parser.add_argument("--output", default="generated/month05-release-capstone")
    parser.add_argument("--test", action="store_true")
    args = parser.parse_args()

    if args.test:
        suite = unittest.defaultTestLoader.loadTestsFromTestCase(ArtifactCapstoneTests)
        result = unittest.TextTestRunner(verbosity=2).run(suite)
        return 0 if result.wasSuccessful() else 1

    report_path = run_review(Path(args.output))
    print(f"Wrote {report_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
```

This capstone intentionally stops before publishing. The next professional step would be a clean install test from the generated artifacts, then a dry-run publishing checklist in a later month.

## ⚠️ Common Mistakes

- Treating demo artifact creation as a replacement for a real build backend.
- Extracting archives as part of inspection before checking member names.
- Calling an artifact "ready" without metadata.
- Ignoring a forbidden file because the package still imports.
- Skipping a written report and relying on memory.

## 💡 Reminder

Release confidence comes from evidence: what was built, what was inspected, what passed, what failed, and what remains to test.

## 🧼 Clean-Code Lens

- Use dataclasses for review results.
- Keep archive creation, inspection, reporting, and tests in separate functions.
- Return an exit code from `main()`.
- Keep generated output inside a predictable project folder.
- Do not include real credentials, private paths, or live package-index calls.

## 🧪 Practice Tasks

1. Add a rule that the report must contain exactly one wheel and one sdist.
2. Add an intentionally unsafe archive member to a copied demo and verify that it is rejected.
3. Add a metadata-name comparison between wheel and sdist.
4. Write a short release note explaining why this artifact is ready or not ready for clean install testing.

## ✅ Knowledge Check

1. What evidence does the capstone report capture?
2. Why does the script inspect archives without extracting them?
3. Why is demo artifact creation not the same as a real build?
4. What makes an artifact ready for the next install-test gate in this capstone?
5. What should happen before publishing to a package index?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: artifact name, kind, metadata, unsafe members, forbidden members
END

QUESTION 2
BEGIN
  CONSIDER: path traversal, untrusted input, safe review boundary
END

QUESTION 3
BEGIN
  CONSIDER: build backend, source tree, metadata generation, real artifacts
END

QUESTION 4
BEGIN
  CONSIDER: metadata present, no unsafe paths, no forbidden files
END

QUESTION 5
BEGIN
  CONSIDER: clean install test, review approval, credentials outside artifacts
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: zipfile](https://docs.python.org/3.14/library/zipfile.html)
- [Official Python 3.14 documentation: tarfile](https://docs.python.org/3.14/library/tarfile.html)
- [Official Python 3.14 documentation: unittest](https://docs.python.org/3.14/library/unittest.html)
- [Python Packaging User Guide: The packaging flow](https://packaging.python.org/en/latest/flow/)
- [Python Packaging User Guide: Binary distribution format](https://packaging.python.org/specifications/binary-distribution-format/)

## 🧭 Takeaways

- Local artifact review is a release gate, not busywork.
- Archive inspection should happen before extraction or installation.
- A professional report makes the next release decision easier to review.

