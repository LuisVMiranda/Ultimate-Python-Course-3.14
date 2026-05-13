import zipapp
import zipfile
from pathlib import Path


def create_demo_source(root: Path) -> Path:
    source = root / "star_orchard_app"
    source.mkdir(parents=True, exist_ok=True)
    (source / "__main__.py").write_text(
        'def main():\n    print("Star Orchard smoke launch")\n\n'
        'if __name__ == "__main__":\n    main()\n',
        encoding="utf-8",
    )
    return source


def build_zipapp(source: Path, output: Path) -> None:
    zipapp.create_archive(source, target=output, interpreter="/usr/bin/env python3")


def archive_contains_main(archive: Path) -> bool:
    with zipfile.ZipFile(archive) as built:
        return "__main__.py" in built.namelist()


def main() -> None:
    root = Path(".release-check-demo")
    root.mkdir(exist_ok=True)
    source = create_demo_source(root)
    archive = root / "star-orchard.pyz"
    build_zipapp(source, archive)
    print({"archive": archive.name, "has_main": archive_contains_main(archive)})


if __name__ == "__main__":
    main()
