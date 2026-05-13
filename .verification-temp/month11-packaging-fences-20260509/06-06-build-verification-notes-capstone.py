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