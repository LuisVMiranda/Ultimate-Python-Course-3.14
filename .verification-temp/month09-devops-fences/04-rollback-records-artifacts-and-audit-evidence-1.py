from __future__ import annotations

import hashlib
import json
from pathlib import Path


def build_evidence(service: str, version: str, rollback_version: str) -> dict[str, object]:
    return {
        "service": service,
        "version": version,
        "environment": "staging",
        "status": "ready",
        "checks": [{"name": "startup", "ok": True}, {"name": "version", "ok": True}],
        "rollback_version": rollback_version,
    }


def write_evidence(evidence: dict[str, object], output_dir: Path) -> Path:
    output_dir.mkdir(parents=True, exist_ok=True)
    payload = json.dumps(evidence, indent=2, sort_keys=True)
    digest = hashlib.sha256(payload.encode("utf-8")).hexdigest()[:16]
    final_payload = dict(evidence)
    final_payload["evidence_hash"] = digest

    path = output_dir / "release-evidence.json"
    path.write_text(json.dumps(final_payload, indent=2, sort_keys=True), encoding="utf-8")
    return path


target = Path(".verification-temp") / "month09-lesson04-evidence"
evidence_path = write_evidence(build_evidence("orders-api", "2026.05.04", "2026.04.28"), target)
print(evidence_path.as_posix())