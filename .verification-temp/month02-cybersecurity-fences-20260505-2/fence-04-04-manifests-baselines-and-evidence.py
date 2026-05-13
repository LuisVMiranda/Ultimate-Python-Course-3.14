from __future__ import annotations

import hashlib
import json
import shutil
import unittest
from dataclasses import asdict, dataclass
from pathlib import Path


@dataclass(frozen=True)
class ManifestEntry:
    relative_path: str
    size_bytes: int
    sha256: str


def sha256_for_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as file:
        for chunk in iter(lambda: file.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def build_manifest(workspace: Path, suffixes: set[str]) -> list[ManifestEntry]:
    root = workspace.resolve()
    entries: list[ManifestEntry] = []
    for path in sorted(root.rglob("*")):
        if not path.is_file() or path.suffix.lower() not in suffixes:
            continue
        resolved = path.resolve()
        if root not in resolved.parents:
            continue
        relative_path = resolved.relative_to(root).as_posix()
        entries.append(ManifestEntry(relative_path, resolved.stat().st_size, sha256_for_file(resolved)))
    return entries


def write_manifest(entries: list[ManifestEntry], destination: Path) -> None:
    payload = {
        "generated_by": "training-file-integrity-manifest",
        "entries": [asdict(entry) for entry in entries],
    }
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(json.dumps(payload, indent=2, sort_keys=True), encoding="utf-8")


def read_manifest(path: Path) -> list[ManifestEntry]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    return [ManifestEntry(**item) for item in payload["entries"]]


class ManifestTests(unittest.TestCase):
    def setUp(self) -> None:
        self.base = Path(".verification-temp/cyber-month02-lesson04")
        if self.base.exists():
            shutil.rmtree(self.base)
        self.workspace = self.base / "workspace"
        self.workspace.mkdir(parents=True)
        (self.workspace / "app.py").write_text("print('hello')\n", encoding="utf-8")
        (self.workspace / "secret.tmp").write_text("do not include\n", encoding="utf-8")

    def test_manifest_uses_relative_paths_and_allowed_suffixes(self) -> None:
        entries = build_manifest(self.workspace, {".py"})
        self.assertEqual([entry.relative_path for entry in entries], ["app.py"])
        self.assertEqual(entries[0].size_bytes, len((self.workspace / "app.py").read_bytes()))

    def test_write_and_read_manifest(self) -> None:
        manifest_path = self.base / "manifest.json"
        entries = build_manifest(self.workspace, {".py"})
        write_manifest(entries, manifest_path)
        loaded = read_manifest(manifest_path)
        self.assertEqual(loaded, entries)


if __name__ == "__main__":
    unittest.main()
