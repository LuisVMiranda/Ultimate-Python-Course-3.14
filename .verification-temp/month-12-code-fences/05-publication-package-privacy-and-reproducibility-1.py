from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, dataclass
from pathlib import Path


PRIVATE_HINTS = ("name", "email", "phone", "address", "comment")


@dataclass(frozen=True)
class Manifest:
    contract_version: str
    source_file: str
    source_sha256: str
    source_rows: int
    report_file: str
    evidence_file: str
    publishable: bool
    limitation: str


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as file:
        for chunk in iter(lambda: file.read(8192), b""):
            digest.update(chunk)
    return digest.hexdigest()


def has_private_columns(columns: list[str]) -> bool:
    lowered_columns = [column.lower() for column in columns]
    return any(
        hint in column
        for column in lowered_columns
        for hint in PRIVATE_HINTS
    )


def write_manifest(manifest: Manifest, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(asdict(manifest), indent=2, sort_keys=True) + "\n", encoding="utf-8")


workspace = Path(".verification-temp") / "manifest-demo"
workspace.mkdir(parents=True, exist_ok=True)
source = workspace / "accounts.csv"
source.write_text("account_id,segment,monthly_revenue\nA-100,Enterprise,1400\n", encoding="utf-8")

columns = ["account_id", "segment", "monthly_revenue"]
manifest = Manifest(
    contract_version="portfolio-analysis-v1",
    source_file=source.name,
    source_sha256=sha256_file(source),
    source_rows=1,
    report_file="portfolio-report.md",
    evidence_file="evidence.json",
    publishable=not has_private_columns(columns),
    limitation="Synthetic one-row demo only; real analysis needs larger aggregate evidence.",
)

write_manifest(manifest, workspace / "manifest.json")
print((workspace / "manifest.json").read_text(encoding="utf-8"))
