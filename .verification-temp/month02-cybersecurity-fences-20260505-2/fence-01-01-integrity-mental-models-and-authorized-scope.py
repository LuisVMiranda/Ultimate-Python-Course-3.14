from __future__ import annotations

import hashlib
import json
import shutil
import unittest
from dataclasses import asdict, dataclass
from pathlib import Path


@dataclass(frozen=True)
class FileEvidence:
    relative_path: str
    size_bytes: int
    sha256: str


def sha256_for_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as file:
        for chunk in iter(lambda: file.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def collect_evidence(workspace: Path, relative_name: str) -> FileEvidence:
    root = workspace.resolve()
    target = (root / relative_name).resolve()
    if root != target and root not in target.parents:
        raise ValueError("file must stay inside the authorized workspace")
    if not target.is_file():
        raise FileNotFoundError(relative_name)
    return FileEvidence(relative_name, target.stat().st_size, sha256_for_file(target))


def write_evidence(evidence: FileEvidence, destination: Path) -> None:
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(json.dumps(asdict(evidence), indent=2), encoding="utf-8")


class IntegrityMentalModelTests(unittest.TestCase):
    def setUp(self) -> None:
        self.base = Path(".verification-temp/cyber-month02-lesson01")
        if self.base.exists():
            shutil.rmtree(self.base)
        self.workspace = self.base / "workspace"
        self.workspace.mkdir(parents=True)
        (self.workspace / "settings.txt").write_text("mode=safe\n", encoding="utf-8")

    def test_collects_digest_without_file_contents(self) -> None:
        evidence = collect_evidence(self.workspace, "settings.txt")
        self.assertEqual(evidence.relative_path, "settings.txt")
        self.assertEqual(evidence.size_bytes, len((self.workspace / "settings.txt").read_bytes()))
        self.assertEqual(len(evidence.sha256), 64)

    def test_rejects_path_escape(self) -> None:
        with self.assertRaises(ValueError):
            collect_evidence(self.workspace, "../outside.txt")


if __name__ == "__main__":
    unittest.main()
