from pathlib import Path, PurePosixPath
import json
import tarfile
import zipfile


SDIST_FILES = {
    "ticket-notes-0.9.0/pyproject.toml": "[project]\nname = \"ticket-notes\"\n",
    "ticket-notes-0.9.0/src/ticket_notes/__init__.py": "__version__ = '0.9.0'\n",
    "ticket-notes-0.9.0/README.md": "# Ticket Notes\n",
    "ticket-notes-0.9.0/LICENSE": "Fictional training license.\n",
}

WHEEL_FILES = {
    "ticket_notes/__init__.py": "__version__ = '0.9.0'\n",
    "ticket_notes-0.9.0.dist-info/METADATA": "Name: ticket-notes\nVersion: 0.9.0\n",
    "ticket_notes-0.9.0.dist-info/WHEEL": "Wheel-Version: 1.0\n",
    "ticket_notes-0.9.0.dist-info/RECORD": "",
}

PRIVATE_MARKERS = ("secret=", "password", ".env", "customer:")


def create_sdist(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    staging = path.parent / "sdist-staging"
    for relative_path, content in SDIST_FILES.items():
        file_path = staging / relative_path
        file_path.parent.mkdir(parents=True, exist_ok=True)
        file_path.write_text(content, encoding="utf-8")
    with tarfile.open(path, "w:gz") as archive:
        for file_path in sorted(staging.rglob("*")):
            if file_path.is_file():
                archive.add(file_path, arcname=file_path.relative_to(staging).as_posix())


def create_wheel(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(path, "w") as archive:
        for relative_path, content in sorted(WHEEL_FILES.items()):
            archive.writestr(relative_path, content)


def safe_archive_name(name: str) -> bool:
    parsed = PurePosixPath(name)
    return not parsed.is_absolute() and ".." not in parsed.parts


def inspect_sdist(path: Path) -> list[str]:
    with tarfile.open(path, "r:gz") as archive:
        return sorted(member.name for member in archive.getmembers() if member.isfile())


def inspect_wheel(path: Path) -> list[str]:
    with zipfile.ZipFile(path) as archive:
        return sorted(name for name in archive.namelist() if not name.endswith("/"))


def content_has_private_markers(path: Path) -> list[str]:
    markers: set[str] = set()
    if path.suffix == ".whl":
        with zipfile.ZipFile(path) as archive:
            for name in archive.namelist():
                text = archive.read(name).decode("utf-8", errors="ignore").lower()
                markers.update(marker for marker in PRIVATE_MARKERS if marker in text)
    else:
        with tarfile.open(path, "r:gz") as archive:
            for member in archive.getmembers():
                if member.isfile():
                    extracted = archive.extractfile(member)
                    if extracted is not None:
                        text = extracted.read().decode("utf-8", errors="ignore").lower()
                        markers.update(marker for marker in PRIVATE_MARKERS if marker in text)
    return sorted(markers)


def review_archive(name: str, members: list[str], markers: list[str]) -> dict[str, object]:
    unsafe = [member for member in members if not safe_archive_name(member)]
    return {
        "artifact": name,
        "member_count": len(members),
        "members": members,
        "unsafe_paths": unsafe,
        "private_markers": markers,
        "review_blocked": bool(unsafe or markers),
    }


def main() -> None:
    root = Path("generated/month11-archive-review")
    sdist = root / "ticket_notes-0.9.0.tar.gz"
    wheel = root / "ticket_notes-0.9.0-py3-none-any.whl"
    report_path = root / "archive-content-report.json"

    create_sdist(sdist)
    create_wheel(wheel)
    report = {
        "source_distribution": review_archive(
            sdist.name,
            inspect_sdist(sdist),
            content_has_private_markers(sdist),
        ),
        "wheel": review_archive(
            wheel.name,
            inspect_wheel(wheel),
            content_has_private_markers(wheel),
        ),
        "archives_extracted_to_install_location": False,
    }
    report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"Wrote {report_path}")


if __name__ == "__main__":
    main()