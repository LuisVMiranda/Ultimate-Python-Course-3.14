import hashlib
import json
from dataclasses import asdict, dataclass
from pathlib import Path


@dataclass(frozen=True)
class FileFingerprint:
    relative_name: str
    sha256: str
    size_bytes: int


@dataclass(frozen=True)
class RunManifest:
    job_name: str
    status: str
    files_checked: int
    review_items: int
    fingerprints: list[FileFingerprint]


def fingerprint_file(root: Path, path: Path) -> FileFingerprint:
    relative_name = path.relative_to(root).as_posix()
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    return FileFingerprint(relative_name=relative_name, sha256=digest, size_bytes=path.stat().st_size)


def build_manifest(root: Path) -> RunManifest:
    files = sorted(path for path in root.rglob("*") if path.is_file())
    fingerprints = [fingerprint_file(root, path) for path in files]
    return RunManifest(
        job_name="backup-fingerprint-check",
        status="success",
        files_checked=len(fingerprints),
        review_items=0,
        fingerprints=fingerprints,
    )


def save_manifest(path: Path, manifest: RunManifest) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = asdict(manifest)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True), encoding="utf-8")


workspace = Path(".verification-temp") / "lesson04-idempotency"
source = workspace / "source"
source.mkdir(parents=True, exist_ok=True)
(source / "orders.txt").write_text("order_count=12\n", encoding="utf-8")
(source / "summary.txt").write_text("ready\n", encoding="utf-8")

manifest = build_manifest(source)
save_manifest(workspace / "manifest.json", manifest)

print(manifest.files_checked)
print(manifest.fingerprints[0].relative_name)