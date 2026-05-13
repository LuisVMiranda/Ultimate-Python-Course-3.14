from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path
from tempfile import TemporaryDirectory


ALLOWED_SUFFIXES = {".env", ".py", ".json", ".toml", ".yaml", ".yml", ".md"}
SKIP_DIRS = {".git", ".venv", "__pycache__", "node_modules"}
MAX_BYTES = 20_000
PATTERNS = {
    "api_key": re.compile(r"(?i)\b(api[_-]?key)\s*=\s*['\"]?([a-z0-9_\-]{12,})"),
    "token": re.compile(r"(?i)\b(token)\s*=\s*['\"]?([a-z0-9._\-]{16,})"),
    "password": re.compile(r"(?i)\b(password)\s*=\s*['\"]?([^\s'\"]{8,})"),
}


def workspace_temp_base() -> Path:
    base = Path.cwd() / ".verification-temp" / "month09-secret-scan-demo"
    base.mkdir(parents=True, exist_ok=True)
    return base


@dataclass(frozen=True)
class LeakFinding:
    path: str
    line: int
    kind: str
    evidence: str


def ensure_inside(root: Path, candidate: Path) -> Path:
    resolved_root = root.resolve()
    resolved_candidate = candidate.resolve()
    if resolved_candidate != resolved_root and resolved_root not in resolved_candidate.parents:
        raise ValueError("scan path must stay inside the approved workspace")
    return resolved_candidate


def redact_line(line: str) -> str:
    return re.sub(r"=\s*['\"]?[^'\"\s]+", "= [REDACTED]", line.strip())


def iter_scannable_files(root: Path) -> list[Path]:
    root = root.resolve()
    files: list[Path] = []
    for path in root.rglob("*"):
        if any(part in SKIP_DIRS for part in path.parts):
            continue
        if not path.is_file() or path.suffix.lower() not in ALLOWED_SUFFIXES:
            continue
        if path.stat().st_size > MAX_BYTES:
            continue
        files.append(path)
    return sorted(files)


def scan_file(path: Path, root: Path) -> list[LeakFinding]:
    path = ensure_inside(root, path)
    findings: list[LeakFinding] = []
    for line_number, line in enumerate(path.read_text(encoding="utf-8", errors="replace").splitlines(), start=1):
        for kind, pattern in PATTERNS.items():
            if pattern.search(line):
                findings.append(LeakFinding(str(path.relative_to(root.resolve())), line_number, kind, redact_line(line)))
    return findings


def scan_workspace(root: Path) -> list[LeakFinding]:
    root = root.resolve()
    findings: list[LeakFinding] = []
    for path in iter_scannable_files(root):
        findings.extend(scan_file(path, root))
    return findings


def main() -> None:
    with TemporaryDirectory(dir=workspace_temp_base()) as tmp:
        root = Path(tmp)
        (root / "app.env").write_text("API_KEY='abc123456789xyz'\nDEBUG=true\n", encoding="utf-8")
        (root / ".git").mkdir()
        (root / ".git" / "ignored.env").write_text("TOKEN=shouldnotbesearched123\n", encoding="utf-8")
        for finding in scan_workspace(root):
            print(f"{finding.path}:{finding.line}:{finding.kind}:{finding.evidence}")


if __name__ == "__main__":
    main()