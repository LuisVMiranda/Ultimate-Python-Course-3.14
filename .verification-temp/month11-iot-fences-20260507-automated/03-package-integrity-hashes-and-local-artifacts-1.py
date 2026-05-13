import hashlib
import zipfile
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class PackageCheck:
    ok: bool
    reason: str
    actual_sha256: str | None = None
    names: tuple[str, ...] = ()


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as file:
        for chunk in iter(lambda: file.read(1024 * 64), b""):
            digest.update(chunk)
    return digest.hexdigest()


def safe_zip_names(path: Path) -> tuple[str, ...]:
    with zipfile.ZipFile(path) as archive:
        names = tuple(sorted(archive.namelist()))
    for name in names:
        parts = Path(name).parts
        if Path(name).is_absolute() or ".." in parts:
            raise ValueError("archive contains unsafe path names")
    return names


def check_package(package_path: Path, expected_sha256: str) -> PackageCheck:
    if package_path.is_absolute():
        return PackageCheck(False, "package path must be relative")
    if not package_path.exists():
        return PackageCheck(False, "package file is missing")
    if not package_path.is_file():
        return PackageCheck(False, "package path is not a file")
    if package_path.stat().st_size == 0:
        return PackageCheck(False, "package file is empty")

    actual = sha256_file(package_path)
    if actual != expected_sha256.lower():
        return PackageCheck(False, "package hash does not match manifest", actual)

    try:
        names = safe_zip_names(package_path)
    except (zipfile.BadZipFile, ValueError) as exc:
        return PackageCheck(False, f"zip inspection failed: {exc}", actual)

    required = {"app/main.py", "release-notes.txt"}
    if not required.issubset(set(names)):
        return PackageCheck(False, "package is missing required teaching files", actual, names)

    return PackageCheck(True, "package passed local integrity checks", actual, names)