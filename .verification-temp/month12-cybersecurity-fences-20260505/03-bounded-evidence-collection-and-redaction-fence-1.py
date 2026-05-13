from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass
from pathlib import Path


SECRET_RE = re.compile(r"(?i)(token|password|api[_-]?key)\s*[:=]\s*([^\s,;]+)")
EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")


@dataclass(frozen=True)
class EvidenceRecord:
    relative_path: str
    size_bytes: int
    sha256: str
    preview: str
    flags: tuple[str, ...]


def ensure_inside(root: Path, candidate: Path) -> Path:
    resolved_root = root.resolve()
    resolved_candidate = candidate.resolve()
    if resolved_candidate != resolved_root and resolved_root not in resolved_candidate.parents:
        raise ValueError("candidate path escaped approved root")
    return resolved_candidate


def redact_text(text: str) -> str:
    text = SECRET_RE.sub(lambda match: f"{match.group(1)}=[REDACTED]", text)
    return EMAIL_RE.sub("[EMAIL]", text)


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(8192), b""):
            digest.update(chunk)
    return digest.hexdigest()


def collect_evidence(source_root: Path, allowed_suffixes: tuple[str, ...], max_file_bytes: int) -> list[EvidenceRecord]:
    root = source_root.resolve()
    records: list[EvidenceRecord] = []
    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue
        safe_path = ensure_inside(root, path)
        flags: list[str] = []
        if safe_path.suffix.lower() not in allowed_suffixes:
            continue
        size = safe_path.stat().st_size
        if size > max_file_bytes:
            records.append(EvidenceRecord(str(safe_path.relative_to(root)), size, "", "", ("skipped-too-large",)))
            continue
        text = safe_path.read_text(encoding="utf-8", errors="replace")
        if SECRET_RE.search(text):
            flags.append("secret-like-text")
        if EMAIL_RE.search(text):
            flags.append("email-like-text")
        records.append(
            EvidenceRecord(
                relative_path=str(safe_path.relative_to(root)),
                size_bytes=size,
                sha256=file_sha256(safe_path),
                preview=redact_text(text[:160]),
                flags=tuple(flags),
            )
        )
    return records


if __name__ == "__main__":
    fixture_root = Path.cwd() / ".verification-temp" / "month12-evidence-demo" / "fixtures"
    fixture_root.mkdir(parents=True, exist_ok=True)
    (fixture_root / "sample.log").write_text("user=maya@example.test token=abc123 status=failed", encoding="utf-8")
    for record in collect_evidence(fixture_root, (".log", ".txt", ".json"), 20_000):
        print(record)