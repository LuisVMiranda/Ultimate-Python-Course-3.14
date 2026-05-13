from __future__ import annotations

import re
from pathlib import Path


ALLOWED_SUFFIXES = {".log", ".txt"}
MAX_LOG_BYTES = 1_000_000
SECRET_PATTERNS = [
    re.compile(r"(?i)\bauthorization=Bearer\s+\S+"),
    re.compile(r"(?i)\b(token|api_key|password)=\S+"),
    re.compile(r"(?i)\bBearer\s+[A-Za-z0-9._~+/=-]+"),
]


def ensure_inside_workspace(workspace: Path, candidate: Path) -> Path:
    root = workspace.resolve()
    resolved = candidate.resolve()
    if resolved != root and root not in resolved.parents:
        raise ValueError("log path must stay inside the approved workspace")
    return resolved


def redact_secrets(line: str) -> str:
    redacted = line
    for pattern in SECRET_PATTERNS:
        redacted = pattern.sub(lambda match: match.group(0).split("=", 1)[0] + "=[REDACTED]" if "=" in match.group(0) else "Bearer [REDACTED]", redacted)
    return redacted


def collect_log_lines(workspace: Path) -> list[str]:
    root = workspace.resolve()
    lines: list[str] = []
    for path in sorted(root.rglob("*")):
        resolved = ensure_inside_workspace(root, path)
        if not resolved.is_file():
            continue
        if resolved.suffix.lower() not in ALLOWED_SUFFIXES:
            continue
        if resolved.stat().st_size > MAX_LOG_BYTES:
            continue
        for line in resolved.read_text(encoding="utf-8").splitlines():
            if line.strip():
                lines.append(redact_secrets(line))
    return lines


demo_root = Path(".verification-temp/cyber-month03-collection")
demo_root.mkdir(parents=True, exist_ok=True)
(demo_root / "auth.log").write_text(
    "2026-05-05T08:00:00+00:00 event=login_failed user=ana token=abc123\n",
    encoding="utf-8",
)

print(collect_log_lines(demo_root))
