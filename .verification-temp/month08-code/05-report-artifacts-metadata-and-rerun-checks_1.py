from __future__ import annotations

import hashlib
import json
from datetime import UTC, datetime
from pathlib import Path


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as file:
        for chunk in iter(lambda: file.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def build_metadata(
    input_path: Path,
    output_path: Path,
    row_count: int,
    warnings: list[str],
) -> dict[str, object]:
    return {
        "created_at_utc": datetime.now(UTC).isoformat(timespec="seconds"),
        "input_name": input_path.name,
        "input_sha256": file_sha256(input_path),
        "output_name": output_path.name,
        "row_count": row_count,
        "warnings": warnings,
    }


def write_metadata(metadata: dict[str, object], metadata_path: Path) -> None:
    metadata_path.parent.mkdir(parents=True, exist_ok=True)
    metadata_path.write_text(
        json.dumps(metadata, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )


def compare_input_fingerprint(old: dict[str, object], new: dict[str, object]) -> str:
    if old.get("input_sha256") == new.get("input_sha256"):
        return "Input fingerprint matches previous run."
    return "Input fingerprint changed; review source data before comparing results."
