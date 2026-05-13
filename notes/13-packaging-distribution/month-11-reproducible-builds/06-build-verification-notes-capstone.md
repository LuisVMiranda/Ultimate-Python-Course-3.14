# Build Verification Notes Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Create a controlled fictional package release evidence folder.
- Generate source manifests, environment records, artifact hashes, archive reviews, and build verification notes.
- Detect missing artifacts, private markers, and unsafe archive paths.
- Test the verification workflow without building, installing, uploading, or using credentials.

## 🧠 Layman Explanation

This capstone is a release evidence desk check. The script creates a fictional package release, reviews the files, and writes a report that says whether local evidence is blocked. It does not claim the package is published, approved, or safe for every user.

> Key mental model: reproducible build review produces evidence for the next decision, not automatic permission to release.

The capstone writes everything under `generated/`. It uses only Python's standard library. It does not install packages, call build tools, upload artifacts, contact package indexes, read secrets, run shell commands, or use real private paths.

## 🌍 Why This Matters

Reproducible release work combines several professional habits: deterministic reports, source manifests, environment records, artifact hashes, archive inspection, private-marker scanning, tests, and clear approval boundaries. A maintainer who can build this kind of local verifier is better prepared to work with real release pipelines later.

This capstone applies Packaging and Distribution review, Cybersecurity review, Testing and Quality review, and Proofreading review together.

## 📚 Concept Walkthrough

| Capstone Part | Evidence Produced | Review Purpose |
|---|---|---|
| Source manifest | Paths and SHA-256 hashes | Confirms source inputs |
| Environment record | Python and metadata facts | Explains build context |
| Artifact manifest | Artifact names, sizes, and hashes | Confirms reviewed outputs |
| Archive review | Member lists and marker scan | Checks package contents |
| Verification report | Blockers, warnings, remaining gates | Supports release-owner decision |
| Tests | Controlled pass and fail cases | Proves checker behavior |

The report can say "no local blockers found." It must not say "published" or "approved."

## 💻 Code Example

Run this script from the repository root or a practice folder. It writes controlled demo evidence and a report under `generated/month11-build-verification-capstone/`.

```python
from dataclasses import dataclass
from pathlib import Path, PurePosixPath
import argparse
import hashlib
import json
import platform
import tarfile
import tomllib
import unittest
import zipfile


PYPROJECT_TEXT = """
[build-system]
requires = ["example-backend==1.0.0"]
build-backend = "example_backend.build"

[project]
name = "ticket-notes"
version = "0.9.0"
requires-python = ">=3.14"
dependencies = []
"""

SOURCE_FILES = {
    "pyproject.toml": PYPROJECT_TEXT,
    "src/ticket_notes/__init__.py": "__version__ = '0.9.0'\n",
    "src/ticket_notes/formatting.py": """
def clean_title(value: str) -> str:
    cleaned = " ".join(value.split())
    if not cleaned:
        raise ValueError("Title cannot be empty")
    return cleaned.title()
""",
    "README.md": "# Ticket Notes\n\nFictional package for release evidence practice.\n",
    "LICENSE": "Fictional training license.\n",
}

PRIVATE_MARKERS = ("secret=", "password", ".env", "customer:", "private-index")


@dataclass(frozen=True)
class VerificationReport:
    source_file_count: int
    environment: dict[str, object]
    artifacts: dict[str, dict[str, object]]
    archive_reviews: dict[str, dict[str, object]]
    blockers: tuple[str, ...]
    warnings: tuple[str, ...]
    remaining_gates: tuple[str, ...]

    @property
    def no_local_blockers_found(self) -> bool:
        return not self.blockers


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as file:
        for chunk in iter(lambda: file.read(8192), b""):
            digest.update(chunk)
    return digest.hexdigest()


def write_source_tree(root: Path) -> None:
    for relative_path, content in SOURCE_FILES.items():
        path = root / relative_path
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content.strip() + "\n", encoding="utf-8")


def source_manifest(source_root: Path) -> list[dict[str, str]]:
    return [
        {
            "path": path.relative_to(source_root).as_posix(),
            "sha256": sha256_file(path),
        }
        for path in sorted(source_root.rglob("*"))
        if path.is_file()
    ]


def load_project_metadata(source_root: Path) -> dict[str, str]:
    data = tomllib.loads((source_root / "pyproject.toml").read_text(encoding="utf-8"))
    project = data.get("project", {})
    build_system = data.get("build-system", {})
    project_data = project if isinstance(project, dict) else {}
    build_data = build_system if isinstance(build_system, dict) else {}
    return {
        "name": str(project_data.get("name", "")),
        "version": str(project_data.get("version", "")),
        "requires_python": str(project_data.get("requires-python", "")),
        "build_backend": str(build_data.get("build-backend", "")),
    }


def create_sdist(source_root: Path, artifact_path: Path, metadata: dict[str, str]) -> None:
    top_level = f"{metadata['name'].replace('-', '_')}-{metadata['version']}"
    artifact_path.parent.mkdir(parents=True, exist_ok=True)
    with tarfile.open(artifact_path, "w:gz") as archive:
        for path in sorted(source_root.rglob("*")):
            if path.is_file():
                archive.add(path, arcname=f"{top_level}/{path.relative_to(source_root).as_posix()}")


def create_wheel(artifact_path: Path, metadata: dict[str, str]) -> None:
    artifact_path.parent.mkdir(parents=True, exist_ok=True)
    dist_info = f"{metadata['name'].replace('-', '_')}-{metadata['version']}.dist-info"
    with zipfile.ZipFile(artifact_path, "w") as archive:
        archive.writestr("ticket_notes/__init__.py", "__version__ = '0.9.0'\n")
        archive.writestr("ticket_notes/formatting.py", SOURCE_FILES["src/ticket_notes/formatting.py"].strip() + "\n")
        archive.writestr(f"{dist_info}/METADATA", f"Name: {metadata['name']}\nVersion: {metadata['version']}\n")
        archive.writestr(f"{dist_info}/WHEEL", "Wheel-Version: 1.0\n")
        archive.writestr(f"{dist_info}/RECORD", "")


def artifact_manifest(artifact_root: Path) -> dict[str, dict[str, object]]:
    return {
        path.name: {
            "size": path.stat().st_size,
            "sha256": sha256_file(path),
        }
        for path in sorted(artifact_root.iterdir())
        if path.is_file()
    }


def safe_archive_name(name: str) -> bool:
    parsed = PurePosixPath(name)
    return not parsed.is_absolute() and ".." not in parsed.parts


def scan_text_for_markers(text: str) -> list[str]:
    lowered = text.lower()
    return sorted(marker for marker in PRIVATE_MARKERS if marker in lowered)


def inspect_tar(path: Path) -> tuple[list[str], list[str]]:
    names: list[str] = []
    markers: set[str] = set()
    with tarfile.open(path, "r:gz") as archive:
        for member in archive.getmembers():
            if member.isfile():
                names.append(member.name)
                extracted = archive.extractfile(member)
                if extracted is not None:
                    markers.update(scan_text_for_markers(extracted.read().decode("utf-8", errors="ignore")))
    return sorted(names), sorted(markers)


def inspect_zip(path: Path) -> tuple[list[str], list[str]]:
    names: list[str] = []
    markers: set[str] = set()
    with zipfile.ZipFile(path) as archive:
        for name in archive.namelist():
            if not name.endswith("/"):
                names.append(name)
                markers.update(scan_text_for_markers(archive.read(name).decode("utf-8", errors="ignore")))
    return sorted(names), sorted(markers)


def review_archive(path: Path) -> dict[str, object]:
    if path.name.endswith(".tar.gz"):
        members, markers = inspect_tar(path)
    elif path.name.endswith(".whl"):
        members, markers = inspect_zip(path)
    else:
        members, markers = [], []
    unsafe_paths = [name for name in members if not safe_archive_name(name)]
    return {
        "member_count": len(members),
        "unsafe_paths": unsafe_paths,
        "private_markers": markers,
        "review_blocked": bool(unsafe_paths or markers),
    }


def environment_record(metadata: dict[str, str]) -> dict[str, object]:
    return {
        "project_name": metadata["name"],
        "project_version": metadata["version"],
        "requires_python": metadata["requires_python"],
        "build_backend": metadata["build_backend"],
        "python_version": platform.python_version(),
        "python_implementation": platform.python_implementation(),
        "platform": platform.platform(),
        "timestamp_policy": "controlled before real build execution",
        "package_index_contacted": False,
        "credentials_read": False,
        "upload_attempted": False,
    }


def create_demo_release(root: Path) -> tuple[Path, Path]:
    source_root = root / "source"
    artifact_root = root / "artifacts"
    write_source_tree(source_root)
    metadata = load_project_metadata(source_root)
    create_sdist(source_root, artifact_root / "ticket_notes-0.9.0.tar.gz", metadata)
    create_wheel(artifact_root / "ticket_notes-0.9.0-py3-none-any.whl", metadata)
    return source_root, artifact_root


def build_verification_report(root: Path) -> VerificationReport:
    source_root = root / "source"
    artifact_root = root / "artifacts"
    metadata = load_project_metadata(source_root)
    source_files = source_manifest(source_root)
    artifacts = artifact_manifest(artifact_root)
    archive_reviews = {
        name: review_archive(artifact_root / name)
        for name in artifacts
    }

    blockers: list[str] = []
    warnings: list[str] = ["Independent rebuild still required before real release."]
    artifact_names = set(artifacts)

    if "ticket_notes-0.9.0.tar.gz" not in artifact_names:
        blockers.append("Source distribution artifact is missing")
    if "ticket_notes-0.9.0-py3-none-any.whl" not in artifact_names:
        blockers.append("Wheel artifact is missing")
    for name, review in archive_reviews.items():
        if review["unsafe_paths"]:
            blockers.append(f"{name} contains unsafe archive paths")
        if review["private_markers"]:
            blockers.append(f"{name} contains private markers")

    return VerificationReport(
        source_file_count=len(source_files),
        environment=environment_record(metadata),
        artifacts=artifacts,
        archive_reviews=archive_reviews,
        blockers=tuple(blockers),
        warnings=tuple(warnings),
        remaining_gates=(
            "independent rebuild",
            "clean install test",
            "vulnerability review",
            "release-owner approval",
            "post-release monitoring",
        ),
    )


def write_report(report: VerificationReport, path: Path) -> None:
    payload = {
        "source_file_count": report.source_file_count,
        "environment": report.environment,
        "artifacts": report.artifacts,
        "archive_reviews": report.archive_reviews,
        "blockers": list(report.blockers),
        "warnings": list(report.warnings),
        "remaining_gates": list(report.remaining_gates),
        "no_local_blockers_found": report.no_local_blockers_found,
        "published": False,
        "approved": False,
    }
    path.write_text(json.dumps(payload, indent=2), encoding="utf-8")


class BuildVerificationTests(unittest.TestCase):
    def test_clean_demo_has_no_local_blockers(self) -> None:
        root = Path("generated/month11-test-clean")
        create_demo_release(root)
        report = build_verification_report(root)
        self.assertTrue(report.no_local_blockers_found)

    def test_missing_wheel_blocks_review(self) -> None:
        root = Path("generated/month11-test-missing-wheel")
        create_demo_release(root)
        (root / "artifacts" / "ticket_notes-0.9.0-py3-none-any.whl").unlink()
        report = build_verification_report(root)
        self.assertIn("Wheel artifact is missing", report.blockers)

    def test_private_marker_blocks_review(self) -> None:
        root = Path("generated/month11-test-private-marker")
        source_root, artifact_root = create_demo_release(root)
        (source_root / "README.md").write_text("customer: remove before release\n", encoding="utf-8")
        metadata = load_project_metadata(source_root)
        create_sdist(source_root, artifact_root / "ticket_notes-0.9.0.tar.gz", metadata)
        report = build_verification_report(root)
        self.assertTrue(any("private markers" in blocker for blocker in report.blockers))

    def test_report_does_not_claim_publish_or_approval(self) -> None:
        root = Path("generated/month11-test-report-flags")
        create_demo_release(root)
        report = build_verification_report(root)
        report_path = root / "build-verification-report.json"
        write_report(report, report_path)
        data = json.loads(report_path.read_text(encoding="utf-8"))
        self.assertFalse(data["published"])
        self.assertFalse(data["approved"])


def main() -> int:
    parser = argparse.ArgumentParser(description="Create local build verification notes for a fictional package.")
    parser.add_argument("--output", default="generated/month11-build-verification-capstone")
    parser.add_argument("--test", action="store_true")
    args = parser.parse_args()

    if args.test:
        suite = unittest.defaultTestLoader.loadTestsFromTestCase(BuildVerificationTests)
        result = unittest.TextTestRunner(verbosity=2).run(suite)
        return 0 if result.wasSuccessful() else 1

    root = Path(args.output)
    create_demo_release(root)
    report = build_verification_report(root)
    report_path = root / "build-verification-report.json"
    write_report(report, report_path)
    print(f"Wrote {report_path}")
    return 0 if report.no_local_blockers_found else 1


if __name__ == "__main__":
    raise SystemExit(main())
```

The clean demo produces no local blockers, but the report still records remaining gates and explicitly says it is not published or approved.

## ⚠️ Common Mistakes

- Confusing a local verification report with an actual package build.
- Forgetting to test blocker cases.
- Ignoring source distributions because wheels are faster to install.
- Treating private markers as warnings instead of blockers.
- Removing the final human approval gate because the script passed.

## 💡 Reminder

The capstone is a release evidence generator. It is not a publisher.

## 🧼 Clean-Code Lens

- Keep source creation, artifact creation, archive review, and report writing separate.
- Store blocker cases in tests so future changes cannot quietly weaken the gate.
- Use structured JSON for machine-readable evidence.
- Record negative flags such as `published: false` and `approved: false`.
- Keep all generated files under controlled local folders.

## 🧪 Practice Tasks

1. Add a blocker for missing `LICENSE` in the source distribution.
2. Add a warning when `timestamp_policy` is not controlled.
3. Add a second wheel-shaped artifact and decide how the report should handle it.
4. Add a Markdown summary writer that reads the JSON report.
5. Explain which checks would still belong in real CI before publishing.

## ✅ Knowledge Check

1. What evidence does the capstone create before writing the report?
2. Why does the clean demo still require remaining gates?
3. Why does the private-marker test modify the source and recreate the source distribution?
4. Why should missing wheels and missing source distributions be blockers?
5. Why does the final JSON include `published` and `approved` flags?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: source manifest, environment, artifacts, archive reviews
END

QUESTION 2
BEGIN
  CONSIDER: independent rebuild, install test, security review, owner approval
END

QUESTION 3
BEGIN
  CONSIDER: artifact content, source evidence, release blocker
END

QUESTION 4
BEGIN
  CONSIDER: complete release set, user installation paths, source audit
END

QUESTION 5
BEGIN
  CONSIDER: clear boundary, no upload, no approval
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: unittest](https://docs.python.org/3.14/library/unittest.html)
- [Official Python 3.14 documentation: hashlib](https://docs.python.org/3.14/library/hashlib.html)
- [Official Python 3.14 documentation: tarfile](https://docs.python.org/3.14/library/tarfile.html)
- [Official Python 3.14 documentation: zipfile](https://docs.python.org/3.14/library/zipfile.html)
- [Official Python 3.14 documentation: tomllib](https://docs.python.org/3.14/library/tomllib.html)
- [Python Packaging User Guide: Package formats](https://packaging.python.org/en/latest/discussions/package-formats/)
- [Python Packaging User Guide: build-details.json](https://packaging.python.org/en/latest/specifications/build-details/)
- [Python Packaging User Guide: pylock.toml specification](https://packaging.python.org/en/latest/specifications/pylock-toml/)

## 🧭 Takeaways

- Reproducible build review combines source, environment, artifact, archive, and approval evidence.
- Local verification should prove both passing and blocking cases.
- Passing the capstone means the fictional release can continue to review, not that it has been published or approved.
