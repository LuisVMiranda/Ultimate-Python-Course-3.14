from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class ReportConfig:
    input_csv: Path
    output_dir: Path
    month: str
    public_label: str
    minimum_ticket_count: int


def require_inside(base_dir: Path, candidate: Path) -> Path:
    base = base_dir.resolve()
    resolved = candidate.resolve()
    if not resolved.is_relative_to(base):
        raise ValueError(f"Path must stay inside {base}.")
    return resolved


def load_config(config_path: Path, project_dir: Path) -> ReportConfig:
    raw = json.loads(config_path.read_text(encoding="utf-8"))
    required = {"input_csv", "output_dir", "month", "public_label", "minimum_ticket_count"}
    missing = required.difference(raw)
    if missing:
        raise ValueError(f"Missing config key(s): {', '.join(sorted(missing))}")

    minimum_ticket_count = int(raw["minimum_ticket_count"])
    if minimum_ticket_count < 1:
        raise ValueError("minimum_ticket_count must be at least 1.")

    public_label = str(raw["public_label"]).strip()
    if not public_label:
        raise ValueError("public_label cannot be blank.")

    return ReportConfig(
        input_csv=require_inside(project_dir, project_dir / str(raw["input_csv"])),
        output_dir=require_inside(project_dir, project_dir / str(raw["output_dir"])),
        month=str(raw["month"]),
        public_label=public_label,
        minimum_ticket_count=minimum_ticket_count,
    )
