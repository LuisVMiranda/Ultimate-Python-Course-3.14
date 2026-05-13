from dataclasses import dataclass
from pathlib import Path, PurePosixPath
import io
import tarfile


@dataclass(frozen=True)
class SdistReview:
    name: str
    has_pyproject: bool
    has_pkg_info: bool
    has_source_package: bool
    unsafe_members: tuple[str, ...]


def is_safe_tar_member(name: str) -> bool:
    path = PurePosixPath(name)
    return not path.is_absolute() and ".." not in path.parts


def add_text(archive: tarfile.TarFile, name: str, text: str) -> None:
    data = text.encode("utf-8")
    info = tarfile.TarInfo(name)
    info.size = len(data)
    archive.addfile(info, io.BytesIO(data))


def create_demo_sdist(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    root = "ledger_tools-0.1.0"
    with tarfile.open(path, "w:gz") as archive:
        add_text(archive, f"{root}/pyproject.toml", "[project]\nname = 'ledger-tools'\nversion = '0.1.0'\n")
        add_text(archive, f"{root}/PKG-INFO", "Name: ledger-tools\nVersion: 0.1.0\n")
        add_text(archive, f"{root}/src/ledger_tools/__init__.py", "__version__ = '0.1.0'\n")
        add_text(archive, f"{root}/README.md", "# Ledger Tools\n")


def review_sdist(path: Path) -> SdistReview:
    with tarfile.open(path, "r:gz") as archive:
        names = archive.getnames()

    unsafe = tuple(name for name in names if not is_safe_tar_member(name))
    return SdistReview(
        name=path.name,
        has_pyproject=any(name.endswith("/pyproject.toml") for name in names),
        has_pkg_info=any(name.endswith("/PKG-INFO") for name in names),
        has_source_package=any("/src/ledger_tools/" in name for name in names),
        unsafe_members=unsafe,
    )


if __name__ == "__main__":
    sdist_path = Path("generated") / "month05-sdist" / "ledger_tools-0.1.0.tar.gz"
    create_demo_sdist(sdist_path)
    print(review_sdist(sdist_path))