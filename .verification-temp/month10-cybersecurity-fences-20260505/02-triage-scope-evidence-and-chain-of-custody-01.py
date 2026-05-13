from __future__ import annotations

import hashlib
import shutil
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path


def workspace_temp_base() -> Path:
    base = Path.cwd() / ".verification-temp" / "month10-lesson02"
    base.mkdir(parents=True, exist_ok=True)
    return base


@dataclass(frozen=True)
class EvidenceRecord:
    source_name: str
    copy_name: str
    sha256: str
    byte_size: int
    observed_by: str
    collected_at_utc: str


def sha256_file(path: Path) -> str:
    with path.open("rb") as file_obj:
        return hashlib.file_digest(file_obj, "sha256").hexdigest()


def copy_with_record(source: Path, destination_dir: Path, observed_by: str) -> EvidenceRecord:
    if not source.is_file():
        raise ValueError("source must be an approved file")
    if not observed_by.strip():
        raise ValueError("observer is required")
    destination_dir.mkdir(parents=True, exist_ok=True)
    copy_path = destination_dir / source.name
    shutil.copy2(source, copy_path)
    return EvidenceRecord(
        source_name=source.name,
        copy_name=copy_path.name,
        sha256=sha256_file(copy_path),
        byte_size=copy_path.stat().st_size,
        observed_by=observed_by,
        collected_at_utc=datetime.now(UTC).isoformat(timespec="seconds"),
    )


def main() -> None:
    root = workspace_temp_base()
    source = root / "auth-log.txt"
    bundle = root / "bundle"
    source.write_text("2026-05-05T10:00:00Z login failed for training-user\n", encoding="utf-8")
    record = copy_with_record(source, bundle, "security-analyst")
    print(record)


if __name__ == "__main__":
    main()