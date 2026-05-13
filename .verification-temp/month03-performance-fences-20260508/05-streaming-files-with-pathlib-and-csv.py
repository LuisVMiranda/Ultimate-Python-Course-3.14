from __future__ import annotations

import csv
from collections.abc import Iterator
from pathlib import Path


def ensure_inside_workspace(path: Path, workspace: Path) -> Path:
    resolved_workspace = workspace.resolve()
    resolved_path = path.resolve()
    if resolved_path != resolved_workspace and resolved_workspace not in resolved_path.parents:
        raise ValueError("path must stay inside the workspace")
    return resolved_path


def iter_csv_events(path: Path) -> Iterator[dict[str, str]]:
    with path.open("r", encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file)
        required = {"event_id", "status"}
        if not reader.fieldnames or not required.issubset(reader.fieldnames):
            raise ValueError("CSV must include event_id and status columns")
        for row in reader:
            event_id = (row.get("event_id") or "").strip()
            status = (row.get("status") or "").strip().lower()
            if event_id and status:
                yield {"event_id": event_id, "status": status}


def summarize_csv(path: Path, workspace: Path) -> dict[str, int]:
    safe_path = ensure_inside_workspace(path, workspace)
    counts: dict[str, int] = {}
    for event in iter_csv_events(safe_path):
        status = event["status"]
        counts[status] = counts.get(status, 0) + 1
    return counts


def main() -> None:
    workspace = Path("generated/month03-file-demo")
    workspace.mkdir(parents=True, exist_ok=True)
    csv_path = workspace / "events.csv"
    csv_path.write_text(
        "event_id,status\nEVT-1,open\nEVT-2,waiting\nEVT-3,open\n",
        encoding="utf-8",
    )
    print(summarize_csv(csv_path, workspace))


if __name__ == "__main__":
    main()