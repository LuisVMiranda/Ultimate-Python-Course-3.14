import json
import zipapp
import zipfile
from dataclasses import dataclass
from pathlib import Path, PurePosixPath


@dataclass(frozen=True)
class ReleaseSpec:
    name: str
    version: str
    required_assets: tuple[str, ...]


def validate_spec(spec: ReleaseSpec) -> list[str]:
    issues: list[str] = []
    if not spec.name.strip():
        issues.append("missing release name")
    if not spec.version.count(".") >= 1:
        issues.append("version should look like major.minor or better")
    for asset in spec.required_assets:
        path = PurePosixPath(asset)
        if path.is_absolute() or ".." in path.parts:
            issues.append(f"unsafe asset path: {asset}")
    return issues


def create_source_tree(root: Path, spec: ReleaseSpec) -> Path:
    source = root / "source" / "star_orchard"
    source.mkdir(parents=True, exist_ok=True)
    (source / "__main__.py").write_text(
        f'print("{spec.name} {spec.version} smoke launch")\n',
        encoding="utf-8",
    )
    return source


def build_release(source: Path, output: Path) -> None:
    output.parent.mkdir(parents=True, exist_ok=True)
    zipapp.create_archive(source, target=output)


def inspect_archive(archive: Path) -> dict[str, object]:
    with zipfile.ZipFile(archive) as built:
        names = set(built.namelist())
    return {"has_main": "__main__.py" in names, "file_count": len(names)}


def write_report(root: Path, spec: ReleaseSpec, archive: Path, inspection: dict[str, object]) -> Path:
    report = {
        "name": spec.name,
        "version": spec.version,
        "artifact": archive.name,
        "checks": inspection,
        "absolute_paths_included": False,
    }
    report_path = root / "release-report.json"
    report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    return report_path


def main() -> None:
    root = Path(".release-capstone-demo")
    spec = ReleaseSpec("Star Orchard", "0.1.0", ("levels/level01.json", "text/readme.txt"))
    issues = validate_spec(spec)
    if issues:
        raise SystemExit(f"release blocked: {issues}")
    source = create_source_tree(root, spec)
    archive = root / "dist" / "star-orchard.pyz"
    build_release(source, archive)
    inspection = inspect_archive(archive)
    report_path = write_report(root, spec, archive, inspection)
    print({"artifact": archive.name, "report": report_path.name, "ok": inspection["has_main"]})


if __name__ == "__main__":
    main()
