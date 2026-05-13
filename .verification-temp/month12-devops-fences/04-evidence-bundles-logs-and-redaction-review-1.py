from __future__ import annotations

import hashlib
import json
import re
import zipfile
from pathlib import Path


APPROVED_BUNDLE_FILES = {
    "cloud-ops-report.md",
    "cloud-ops-report.json",
    "sanitized-run.log",
    "manifest.json",
}

SECRET_PATTERNS = [
    re.compile(r"(?i)((?:token|secret|password|api_key)=)([^\s]+)"),
    re.compile(r"(?i)(authorization:\s*bearer\s+)([^\s]+)"),
]


def redact_text(text: str) -> str:
    redacted = text
    for pattern in SECRET_PATTERNS:
        redacted = pattern.sub(lambda match: f"{match.group(1)}<redacted>", redacted)
    return redacted


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as file:
        for chunk in iter(lambda: file.read(64 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def write_manifest(output_dir: Path) -> Path:
    entries: list[dict[str, str]] = []
    for path in sorted(output_dir.iterdir()):
        if path.name == "manifest.json":
            continue
        if path.name in APPROVED_BUNDLE_FILES and path.is_file():
            entries.append({"name": path.name, "sha256": sha256_file(path)})
    manifest_path = output_dir / "manifest.json"
    manifest_path.write_text(json.dumps({"files": entries}, indent=2), encoding="utf-8")
    return manifest_path


def create_bundle(output_dir: Path, bundle_path: Path) -> Path:
    manifest_path = write_manifest(output_dir)
    approved_paths = [
        output_dir / name
        for name in sorted(APPROVED_BUNDLE_FILES)
        if (output_dir / name).exists()
    ]
    if manifest_path not in approved_paths:
        approved_paths.append(manifest_path)

    with zipfile.ZipFile(bundle_path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for path in approved_paths:
            if path.parent.resolve() != output_dir.resolve():
                raise ValueError("bundle file must come from the output directory")
            archive.write(path, arcname=path.name)
    return bundle_path


if __name__ == "__main__":
    output = Path(".verification-temp/month12-lesson04-output")
    output.mkdir(parents=True, exist_ok=True)
    raw_log = "deploy token=abc123 Authorization: Bearer secret-value status=ok"
    (output / "sanitized-run.log").write_text(redact_text(raw_log), encoding="utf-8")
    (output / "cloud-ops-report.md").write_text("# Cloud Ops Report\n", encoding="utf-8")
    (output / "cloud-ops-report.json").write_text("[]\n", encoding="utf-8")
    bundle = create_bundle(output, output / "cloud-ops-evidence.zip")
    print(bundle)