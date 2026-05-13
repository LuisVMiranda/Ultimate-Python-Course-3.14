from __future__ import annotations

import hashlib
import shutil
import unittest
from pathlib import Path


APPROVED_ALGORITHMS = {"sha256", "sha512", "blake2b"}


def digest_file(path: Path, algorithm: str = "sha256") -> str:
    if algorithm not in APPROVED_ALGORITHMS:
        raise ValueError(f"algorithm is not approved for this lesson: {algorithm}")
    digest = hashlib.new(algorithm)
    with path.open("rb") as file:
        for chunk in iter(lambda: file.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def digest_file_with_helper(path: Path) -> str:
    with path.open("rb") as file:
        return hashlib.file_digest(file, "sha256").hexdigest()


class StreamingDigestTests(unittest.TestCase):
    def setUp(self) -> None:
        self.base = Path(".verification-temp/cyber-month02-lesson03")
        if self.base.exists():
            shutil.rmtree(self.base)
        self.base.mkdir(parents=True)
        self.file_a = self.base / "a.txt"
        self.file_b = self.base / "b.txt"
        self.file_a.write_text("release=1\n", encoding="utf-8")
        self.file_b.write_text("release=2\n", encoding="utf-8")

    def test_same_file_matches_helper_digest(self) -> None:
        self.assertEqual(digest_file(self.file_a), digest_file_with_helper(self.file_a))

    def test_different_files_have_different_digests(self) -> None:
        self.assertNotEqual(digest_file(self.file_a), digest_file(self.file_b))

    def test_rejects_weak_algorithm_for_security_context(self) -> None:
        with self.assertRaises(ValueError):
            digest_file(self.file_a, "md5")


if __name__ == "__main__":
    unittest.main()
