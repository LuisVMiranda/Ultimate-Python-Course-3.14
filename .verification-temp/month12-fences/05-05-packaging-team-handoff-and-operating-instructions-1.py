from __future__ import annotations

import zipfile
from pathlib import Path


ALLOWED_BUNDLE_SUFFIXES = {".md", ".json"}


def approved_handoff_files(output_dir: Path) -> list[Path]:
    files: list[Path] = []
    for item in sorted(output_dir.iterdir()):
        if not item.is_file():
            continue
        if item.suffix.lower() in ALLOWED_BUNDLE_SUFFIXES:
            files.append(item)
    return files


def create_handoff_bundle(output_dir: Path, bundle_path: Path) -> Path:
    root = output_dir.resolve()
    target = bundle_path.resolve()
    if not target.parent.is_relative_to(root):
        raise ValueError("bundle must be written inside the output directory")

    files = approved_handoff_files(root)
    with zipfile.ZipFile(target, mode="w", compression=zipfile.ZIP_DEFLATED) as archive:
        for file_path in files:
            archive.write(file_path, arcname=file_path.name)
    return target


def main() -> None:
    output = Path(".verification-temp") / "month12-package"
    output.mkdir(parents=True, exist_ok=True)
    (output / "README.md").write_text("# Toolkit\nRun dry-run first.\n", encoding="utf-8", newline="\n")
    (output / "HANDOFF.md").write_text("# Handoff\nReview evidence.\n", encoding="utf-8", newline="\n")
    (output / "run-evidence.json").write_text('{"schema_version": 1}\n', encoding="utf-8", newline="\n")
    (output / ".env").write_text("SECRET=never bundle this\n", encoding="utf-8", newline="\n")

    bundle = create_handoff_bundle(output, output / "handoff-bundle.zip")
    with zipfile.ZipFile(bundle) as archive:
        print(sorted(archive.namelist()))


if __name__ == "__main__":
    main()