from __future__ import annotations

import hashlib
import json
import time
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd


def file_fingerprint(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def read_existing_metadata(path: Path) -> dict[str, object]:
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def build_summary(input_csv: Path, output_dir: Path, max_seconds: float = 2.0) -> str:
    output_dir.mkdir(parents=True, exist_ok=True)
    metadata_path = output_dir / "refresh-metadata.json"
    fingerprint = file_fingerprint(input_csv)
    previous = read_existing_metadata(metadata_path)

    if previous.get("input_sha256") == fingerprint:
        return "skipped"

    started = time.perf_counter()
    frame = pd.read_csv(input_csv)
    summary = frame.groupby("channel", as_index=False).agg(visits=("visits", "sum"), signups=("signups", "sum"))
    summary.to_csv(output_dir / "channel-summary.csv", index=False)
    elapsed = time.perf_counter() - started

    metadata = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "input_file": input_csv.name,
        "input_sha256": fingerprint,
        "row_count": int(len(frame)),
        "elapsed_seconds": round(elapsed, 4),
        "performance_budget_seconds": max_seconds,
        "budget_status": "ok" if elapsed <= max_seconds else "over_budget",
    }
    metadata_path.write_text(json.dumps(metadata, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return str(metadata["budget_status"])