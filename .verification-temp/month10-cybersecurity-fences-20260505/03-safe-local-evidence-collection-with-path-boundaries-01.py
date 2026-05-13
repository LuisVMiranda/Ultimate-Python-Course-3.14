from __future__ import annotations

from pathlib import Path


ALLOWED_SUFFIXES = {".log", ".txt", ".json", ".csv", ".md"}
SKIP_DIRS = {".git", ".venv", "__pycache__", "node_modules"}
MAX_BYTES = 20_000


def workspace_temp_base() -> Path:
    base = Path.cwd() / ".verification-temp" / "month10-lesson03"
    base.mkdir(parents=True, exist_ok=True)
    return base


def ensure_inside(root: Path, candidate: Path) -> Path:
    resolved_root = root.resolve()
    resolved_candidate = candidate.resolve()
    if resolved_candidate != resolved_root and resolved_root not in resolved_candidate.parents:
        raise ValueError("candidate path is outside the approved collection root")
    return resolved_candidate


def is_collectable(path: Path) -> bool:
    if not path.is_file():
        return False
    if any(part in SKIP_DIRS for part in path.parts):
        return False
    if path.suffix.lower() not in ALLOWED_SUFFIXES:
        return False
    return path.stat().st_size <= MAX_BYTES


def collectable_files(root: Path) -> list[Path]:
    root = root.resolve()
    files: list[Path] = []
    for path in root.rglob("*"):
        path = ensure_inside(root, path)
        if is_collectable(path):
            files.append(path.relative_to(root))
    return sorted(files)


def main() -> None:
    root = workspace_temp_base() / "case"
    root.mkdir(parents=True, exist_ok=True)
    (root / "auth.log").write_text("failed login for training-user\n", encoding="utf-8")
    (root / "memory.bin").write_bytes(b"\x00\x01not collected")
    print([str(path) for path in collectable_files(root)])


if __name__ == "__main__":
    main()