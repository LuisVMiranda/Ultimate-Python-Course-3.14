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