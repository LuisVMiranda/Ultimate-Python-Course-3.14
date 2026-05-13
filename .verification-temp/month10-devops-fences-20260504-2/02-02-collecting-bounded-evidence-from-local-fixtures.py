from __future__ import annotations

import unittest
from dataclasses import dataclass
from pathlib import Path


ALLOWED_FILES = {"service.log", "health.json", "deployments.json"}


@dataclass(frozen=True)
class EvidenceFile:
    name: str
    content: str
    bytes_read: int


@dataclass(frozen=True)
class CollectionResult:
    collected: list[EvidenceFile]
    skipped: list[str]


def is_within_directory(base_dir: Path, candidate: Path) -> bool:
    base = base_dir.resolve()
    target = candidate.resolve()
    return target == base or base in target.parents


def collect_evidence(base_dir: Path, max_bytes: int) -> CollectionResult:
    collected: list[EvidenceFile] = []
    skipped: list[str] = []
    if max_bytes <= 0:
        raise ValueError("max_bytes must be positive")

    for name in sorted(ALLOWED_FILES):
        path = base_dir / name
        if not is_within_directory(base_dir, path):
            skipped.append(f"{name}: outside base directory")
            continue
        if not path.exists():
            skipped.append(f"{name}: missing")
            continue
        size = path.stat().st_size
        if size > max_bytes:
            skipped.append(f"{name}: too large")
            continue
        try:
            content = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            skipped.append(f"{name}: not utf-8 text")
            continue
        collected.append(EvidenceFile(name=name, content=content, bytes_read=size))
    return CollectionResult(collected=collected, skipped=skipped)


class EvidenceCollectionTests(unittest.TestCase):
    def setUp(self) -> None:
        self.fixture = Path(".verification-temp/month10-evidence-fixture")
        self.fixture.mkdir(parents=True, exist_ok=True)
        (self.fixture / "service.log").write_text("ERROR checkout failed\n", encoding="utf-8")
        (self.fixture / "health.json").write_text('{"status": "degraded"}\n', encoding="utf-8")
        (self.fixture / "deployments.json").write_text('{"version": "2026.05.04"}\n', encoding="utf-8")

    def test_collects_allowlisted_files(self) -> None:
        result = collect_evidence(self.fixture, max_bytes=4096)
        names = [item.name for item in result.collected]
        self.assertEqual(names, ["deployments.json", "health.json", "service.log"])
        self.assertEqual(result.skipped, [])

    def test_skips_large_file(self) -> None:
        (self.fixture / "service.log").write_text("x" * 100, encoding="utf-8")
        result = collect_evidence(self.fixture, max_bytes=10)
        self.assertIn("service.log: too large", result.skipped)

    def test_rejects_invalid_size_limit(self) -> None:
        with self.assertRaises(ValueError):
            collect_evidence(self.fixture, max_bytes=0)


if __name__ == "__main__":
    unittest.main()
