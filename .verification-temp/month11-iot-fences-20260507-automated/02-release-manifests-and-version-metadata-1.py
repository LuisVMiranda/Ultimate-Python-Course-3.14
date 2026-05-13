import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class ReleaseManifest:
    version: str
    target_model: str
    minimum_python: str
    package_file: str
    sha256: str
    rollout_percent: int
    rollback_version: str


SENSITIVE_KEY_PARTS = ("password", "secret", "token", "private_key", "url", "hostname", "ip_address", "device_id", "location")


def reject_sensitive_manifest_keys(raw: dict[str, Any]) -> None:
    for key in raw:
        lowered = str(key).lower()
        if any(part in lowered for part in SENSITIVE_KEY_PARTS):
            raise ValueError("manifest contains sensitive or live-infrastructure-looking keys")


def require_text(raw: dict[str, Any], key: str) -> str:
    value = raw.get(key)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{key} must be non-empty text")
    return value.strip()


def validate_sha256(value: str) -> str:
    normalized = value.strip().lower()
    if len(normalized) != 64:
        raise ValueError("sha256 must be 64 hex characters")
    if any(character not in "0123456789abcdef" for character in normalized):
        raise ValueError("sha256 must contain only hex characters")
    return normalized


def validate_manifest(raw: dict[str, Any]) -> ReleaseManifest:
    reject_sensitive_manifest_keys(raw)
    package_file = require_text(raw, "package_file")
    if Path(package_file).is_absolute() or ".." in Path(package_file).parts:
        raise ValueError("package_file must be a safe relative path")

    manifest = ReleaseManifest(
        version=require_text(raw, "version"),
        target_model=require_text(raw, "target_model"),
        minimum_python=require_text(raw, "minimum_python"),
        package_file=package_file,
        sha256=validate_sha256(require_text(raw, "sha256")),
        rollout_percent=int(raw.get("rollout_percent", -1)),
        rollback_version=require_text(raw, "rollback_version"),
    )

    if manifest.minimum_python != "3.14":
        raise ValueError("this course release checklist expects Python 3.14")
    if manifest.target_model not in {"sim-sensor-v1", "sim-gateway-v1"}:
        raise ValueError("unknown teaching target model")
    if not 0 <= manifest.rollout_percent <= 10:
        raise ValueError("first rollout must be between 0 and 10 percent")
    return manifest


def load_manifest(path: Path) -> ReleaseManifest:
    raw = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(raw, dict):
        raise ValueError("manifest must be a JSON object")
    return validate_manifest(raw)


demo_raw = {
    "version": "2.3.0",
    "target_model": "sim-sensor-v1",
    "minimum_python": "3.14",
    "package_file": "packages/sensor-release.zip",
    "sha256": "a" * 64,
    "rollout_percent": 5,
    "rollback_version": "2.2.1",
}

print(validate_manifest(demo_raw))