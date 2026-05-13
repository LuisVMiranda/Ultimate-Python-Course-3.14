from dataclasses import dataclass
from pathlib import PurePosixPath, Path
from zipfile import ZipFile


@dataclass(frozen=True)
class WheelReview:
    name: str
    has_metadata: bool
    has_wheel_file: bool
    unsafe_members: tuple[str, ...]
    package_files: tuple[str, ...]


def is_safe_archive_member(name: str) -> bool:
    path = PurePosixPath(name)
    return not path.is_absolute() and ".." not in path.parts


def create_demo_wheel(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with ZipFile(path, "w") as archive:
        archive.writestr("ledger_tools/__init__.py", "__version__ = '0.1.0'\n")
        archive.writestr("ledger_tools/report.py", "def label(): return 'demo'\n")
        archive.writestr("ledger_tools-0.1.0.dist-info/METADATA", "Name: ledger-tools\nVersion: 0.1.0\n")
        archive.writestr("ledger_tools-0.1.0.dist-info/WHEEL", "Wheel-Version: 1.0\nRoot-Is-Purelib: true\n")


def review_wheel(path: Path) -> WheelReview:
    with ZipFile(path) as archive:
        names = archive.namelist()

    unsafe = tuple(name for name in names if not is_safe_archive_member(name))
    metadata = tuple(name for name in names if name.endswith(".dist-info/METADATA"))
    wheel_file = tuple(name for name in names if name.endswith(".dist-info/WHEEL"))
    package_files = tuple(name for name in names if name.startswith("ledger_tools/"))

    return WheelReview(
        name=path.name,
        has_metadata=bool(metadata),
        has_wheel_file=bool(wheel_file),
        unsafe_members=unsafe,
        package_files=package_files,
    )


if __name__ == "__main__":
    wheel_path = Path("generated") / "month05-wheel" / "ledger_tools-0.1.0-py3-none-any.whl"
    create_demo_wheel(wheel_path)
    review = review_wheel(wheel_path)
    print(review)