import hashlib
import json
import unittest
import zipfile
from pathlib import Path


def make_demo_package(path: Path) -> str:
    path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(path, "w") as archive:
        archive.writestr("app/main.py", "print('local demo only')\n")
        archive.writestr("release-notes.txt", "No hardware access.\n")
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_manifest(path: Path, sha256: str, rollout_percent: int = 5) -> Path:
    data = {
        "version": "2.3.0",
        "target_model": "sim-sensor-v1",
        "minimum_python": "3.14",
        "package_file": "packages/sensor-release.zip",
        "sha256": sha256,
        "rollout_percent": rollout_percent,
        "rollback_version": "2.2.1",
    }
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2), encoding="utf-8")
    return path


class FixtureShapeTests(unittest.TestCase):
    def test_fixture_package_hash_is_stable_for_test_run(self) -> None:
        root = Path(".verification-temp/month11-fixture-shape")
        package_path = root / "packages" / "sensor-release.zip"
        first_hash = make_demo_package(package_path)
        second_hash = hashlib.sha256(package_path.read_bytes()).hexdigest()
        self.assertEqual(first_hash, second_hash)

    def test_manifest_fixture_uses_relative_package_path(self) -> None:
        root = Path(".verification-temp/month11-fixture-shape")
        package_hash = make_demo_package(root / "packages" / "sensor-release.zip")
        manifest_path = write_manifest(root / "manifest.json", package_hash)
        data = json.loads(manifest_path.read_text(encoding="utf-8"))
        self.assertEqual(data["package_file"], "packages/sensor-release.zip")
        self.assertFalse(Path(data["package_file"]).is_absolute())


if __name__ == "__main__":
    unittest.main()