from dataclasses import dataclass
from pathlib import Path
import re
import tomllib


INIT_VERSION_PATTERN = re.compile(r"^__version__\s*=\s*['\"]([^'\"]+)['\"]", re.MULTILINE)


@dataclass(frozen=True)
class VersionSources:
    metadata_version: str
    package_version: str | None
    issues: tuple[str, ...]


def read_pyproject_version(path: Path) -> str:
    data = tomllib.loads(path.read_text(encoding="utf-8"))
    project = data.get("project", {})
    version = project.get("version")
    if not isinstance(version, str) or not version:
        raise ValueError("pyproject.toml must contain a non-empty [project] version")
    return version


def read_init_version(path: Path) -> str | None:
    if not path.exists():
        return None
    match = INIT_VERSION_PATTERN.search(path.read_text(encoding="utf-8"))
    if not match:
        return None
    return match.group(1)


def compare_version_sources(project_root: Path, package_name: str) -> VersionSources:
    metadata_version = read_pyproject_version(project_root / "pyproject.toml")
    init_path = project_root / "src" / package_name / "__init__.py"
    package_version = read_init_version(init_path)
    issues: list[str] = []

    if package_version is None:
        issues.append("Package __version__ was not found")
    elif package_version != metadata_version:
        issues.append("Package __version__ does not match pyproject.toml")

    return VersionSources(
        metadata_version=metadata_version,
        package_version=package_version,
        issues=tuple(issues),
    )


if __name__ == "__main__":
    root = Path("generated/month06-version-source-demo")
    package_dir = root / "src" / "ledger_tools"
    package_dir.mkdir(parents=True, exist_ok=True)
    (root / "pyproject.toml").write_text(
        "[project]\nname = 'ledger-tools'\nversion = '0.6.0'\n",
        encoding="utf-8",
    )
    (package_dir / "__init__.py").write_text("__version__ = '0.6.0'\n", encoding="utf-8")
    print(compare_version_sources(root, "ledger_tools"))