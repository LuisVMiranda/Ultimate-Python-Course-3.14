# Device Release Checklist Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Combine manifest validation, package integrity checks, rollout policy, rollback readiness, reporting, and tests.
- Build a local-only device release checklist that performs dry-run review without touching hardware or networks.
- Run deterministic tests for valid releases, bad hashes, unsafe metadata, missing rollback, and privacy-safe reports.
- Explain what production deployment systems must add beyond this course capstone.

## 🧠 Layman Explanation

This capstone is a release desk for a simulated device team. A package cannot leave the desk unless the label is complete, the file fingerprint matches, the rollout is small, rollback is named, and the report avoids sensitive details.

> Key mental model: a release checklist should slow the team down exactly where mistakes would be expensive.

## 🌍 Why This Matters

Portfolio-ready IoT work should show release discipline. This project demonstrates local artifact verification, structured metadata validation, privacy-aware reporting, deterministic tests, and honest boundaries. It is not a real updater. It does not run package code, extract archives, connect to a server, manage credentials, sign production packages, or approve hardware behavior.

| Capstone part | Professional habit |
|---|---|
| `ReleaseManifest` | Make release facts explicit |
| `load_manifest` | Treat manifest files as untrusted input |
| `check_package` | Verify local artifact bytes before planning |
| `build_release_plan` | Separate approval decision from mutation |
| `write_report` | Keep review output privacy-safe |
| `--test` mode | Prove behavior with deterministic fixtures |

## 📚 Concept Walkthrough

The capstone has seven layers:

1. Create local fake package fixtures.
2. Load and validate a release manifest.
3. Reject sensitive-looking metadata.
4. Compute SHA-256 for the local package.
5. Inspect ZIP member names without extracting the archive.
6. Build a dry-run release plan with blockers or steps.
7. Write a privacy-safe report and run unit tests.

Real production systems need far more: signed packages, key management, device identity, authorization, TLS, staged fleet orchestration, telemetry, audit logging, operator approval, safe install/rollback mechanics, power-loss handling, and hardware safety review.

## 💻 Code Example

```python
import argparse
import hashlib
import json
import unittest
import zipfile
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any


SENSITIVE_KEY_PARTS = ("password", "secret", "token", "private_key", "url", "hostname", "ip_address", "device_id", "location")
REQUIRED_PACKAGE_NAMES = {"app/main.py", "release-notes.txt"}


@dataclass(frozen=True)
class ReleaseManifest:
    version: str
    target_model: str
    minimum_python: str
    package_file: str
    sha256: str
    rollout_percent: int
    rollback_version: str
    safety_review: str


@dataclass(frozen=True)
class PackageCheck:
    ok: bool
    reason: str
    actual_sha256: str | None = None
    names: tuple[str, ...] = ()


@dataclass(frozen=True)
class ReleasePlan:
    approved_for_dry_run: bool
    blockers: tuple[str, ...]
    steps: tuple[str, ...]


def reject_sensitive_keys(raw: dict[str, Any]) -> None:
    for key in raw:
        lowered = str(key).lower()
        if any(part in lowered for part in SENSITIVE_KEY_PARTS):
            raise ValueError("manifest contains sensitive or live-infrastructure-looking keys")


def require_text(raw: dict[str, Any], key: str) -> str:
    value = raw.get(key)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{key} must be non-empty text")
    return value.strip()


def validate_sha256(value: str) -> str:
    normalized = value.strip().lower()
    if len(normalized) != 64:
        raise ValueError("sha256 must be 64 hex characters")
    if any(character not in "0123456789abcdef" for character in normalized):
        raise ValueError("sha256 must contain only hex characters")
    return normalized


def validate_manifest(raw: dict[str, Any]) -> ReleaseManifest:
    reject_sensitive_keys(raw)
    package_file = require_text(raw, "package_file")
    package_path = Path(package_file)
    if package_path.is_absolute() or ".." in package_path.parts:
        raise ValueError("package_file must be a safe relative path")

    manifest = ReleaseManifest(
        version=require_text(raw, "version"),
        target_model=require_text(raw, "target_model"),
        minimum_python=require_text(raw, "minimum_python"),
        package_file=package_file,
        sha256=validate_sha256(require_text(raw, "sha256")),
        rollout_percent=int(raw.get("rollout_percent", -1)),
        rollback_version=require_text(raw, "rollback_version"),
        safety_review=require_text(raw, "safety_review"),
    )

    if manifest.minimum_python != "3.14":
        raise ValueError("this release checklist expects Python 3.14")
    if manifest.target_model not in {"sim-sensor-v1", "sim-gateway-v1"}:
        raise ValueError("unknown teaching target model")
    if not 0 <= manifest.rollout_percent <= 10:
        raise ValueError("first rollout must be between 0 and 10 percent")
    if manifest.safety_review != "simulation-only-no-actuators":
        raise ValueError("safety_review must confirm simulation-only release")

    return manifest


def load_manifest(path: Path) -> ReleaseManifest:
    if path.is_absolute():
        raise ValueError("manifest path must be relative for this local demo")
    raw = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(raw, dict):
        raise ValueError("manifest must be a JSON object")
    return validate_manifest(raw)


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as file:
        for chunk in iter(lambda: file.read(1024 * 64), b""):
            digest.update(chunk)
    return digest.hexdigest()


def safe_zip_names(path: Path) -> tuple[str, ...]:
    with zipfile.ZipFile(path) as archive:
        names = tuple(sorted(archive.namelist()))
    for name in names:
        parts = Path(name).parts
        if Path(name).is_absolute() or ".." in parts:
            raise ValueError("archive contains unsafe path names")
    return names


def check_package(root: Path, manifest: ReleaseManifest) -> PackageCheck:
    package_path = root / manifest.package_file
    if package_path.is_absolute():
        return PackageCheck(False, "package path unexpectedly became absolute")
    if not package_path.exists():
        return PackageCheck(False, "package file is missing")
    if not package_path.is_file():
        return PackageCheck(False, "package path is not a file")
    if package_path.stat().st_size == 0:
        return PackageCheck(False, "package file is empty")

    actual = sha256_file(package_path)
    if actual != manifest.sha256:
        return PackageCheck(False, "package hash does not match manifest", actual)

    try:
        names = safe_zip_names(package_path)
    except (zipfile.BadZipFile, ValueError) as exc:
        return PackageCheck(False, f"zip inspection failed: {exc}", actual)

    if not REQUIRED_PACKAGE_NAMES.issubset(set(names)):
        return PackageCheck(False, "package is missing required teaching files", actual, names)

    return PackageCheck(True, "package passed local integrity checks", actual, names)


def build_release_plan(manifest: ReleaseManifest, package_check: PackageCheck) -> ReleasePlan:
    blockers: list[str] = []
    steps: list[str] = []

    if not package_check.ok:
        blockers.append(package_check.reason)
    if manifest.rollout_percent > 10:
        blockers.append("rollout percent is too high for first-stage teaching policy")
    if not manifest.rollback_version:
        blockers.append("rollback version is required")

    if not blockers:
        steps.extend([
            f"review release {manifest.version} for {manifest.target_model}",
            f"confirm package hash {manifest.sha256[:12]}...",
            f"dry-run first rollout at {manifest.rollout_percent} percent",
            f"keep rollback version {manifest.rollback_version} available",
            "pause before real devices, credentials, networks, actuators, or production installers",
        ])

    return ReleasePlan(not blockers, tuple(blockers), tuple(steps))


def build_report(manifest: ReleaseManifest, package_check: PackageCheck, plan: ReleasePlan) -> dict[str, object]:
    return {
        "release": {
            "version": manifest.version,
            "target_model": manifest.target_model,
            "minimum_python": manifest.minimum_python,
            "rollout_percent": manifest.rollout_percent,
            "rollback_version": manifest.rollback_version,
            "safety_review": manifest.safety_review,
        },
        "package": {
            "ok": package_check.ok,
            "reason": package_check.reason,
            "actual_sha256_prefix": (package_check.actual_sha256 or "")[:12],
            "file_count": len(package_check.names),
        },
        "plan": asdict(plan),
        "privacy_note": "Local simulation only; no real device IDs, exact locations, hostnames, IP addresses, URLs, access tokens, or credential values.",
        "safety_note": "This checklist does not install software, approve hardware behavior, manage signatures, or operate a fleet.",
    }


def write_report(report: dict[str, object], path: Path) -> Path:
    if path.is_absolute():
        raise ValueError("report path must be relative for this local demo")
    lowered = str(path).lower()
    banned = ("password", "secret", "token", "hostname", "ip", "device-id", "location")
    if any(fragment in lowered for fragment in banned):
        raise ValueError("report path contains sensitive-looking text")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    return path


def make_demo_package(path: Path) -> str:
    path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(path, "w") as archive:
        archive.writestr("app/main.py", "print('local deployment demo only')\n")
        archive.writestr("release-notes.txt", "Simulation-only release. No hardware access.\n")
    return sha256_file(path)


def write_demo_manifest(path: Path, package_hash: str, rollout_percent: int = 5) -> Path:
    manifest = {
        "version": "2.3.0",
        "target_model": "sim-sensor-v1",
        "minimum_python": "3.14",
        "package_file": "packages/sensor-release.zip",
        "sha256": package_hash,
        "rollout_percent": rollout_percent,
        "rollback_version": "2.2.1",
        "safety_review": "simulation-only-no-actuators",
    }
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return path


def run_checklist(root: Path, manifest_path: Path, report_path: Path) -> Path:
    manifest = load_manifest(manifest_path)
    package_check = check_package(root, manifest)
    plan = build_release_plan(manifest, package_check)
    return write_report(build_report(manifest, package_check, plan), report_path)


def demo(report_path: Path) -> Path:
    root = Path(".verification-temp/iot-month11-capstone-demo")
    package_hash = make_demo_package(root / "packages" / "sensor-release.zip")
    manifest_path = write_demo_manifest(root / "release-manifest.json", package_hash)
    return run_checklist(root, manifest_path, report_path)


class DeviceReleaseChecklistTests(unittest.TestCase):
    def setUp(self) -> None:
        self.root = Path(".verification-temp/iot-month11-capstone-tests")
        self.package_path = self.root / "packages" / "sensor-release.zip"
        self.package_hash = make_demo_package(self.package_path)

    def test_valid_release_is_approved_for_dry_run(self) -> None:
        manifest_path = write_demo_manifest(self.root / "valid.json", self.package_hash)
        manifest = load_manifest(manifest_path)
        package_check = check_package(self.root, manifest)
        plan = build_release_plan(manifest, package_check)
        self.assertTrue(plan.approved_for_dry_run)
        self.assertEqual(plan.blockers, ())

    def test_bad_hash_blocks_release(self) -> None:
        manifest_path = write_demo_manifest(self.root / "bad-hash.json", "b" * 64)
        manifest = load_manifest(manifest_path)
        package_check = check_package(self.root, manifest)
        plan = build_release_plan(manifest, package_check)
        self.assertFalse(plan.approved_for_dry_run)
        self.assertIn("package hash does not match manifest", plan.blockers)

    def test_sensitive_manifest_key_is_rejected(self) -> None:
        data = {
            "version": "2.3.0",
            "target_model": "sim-sensor-v1",
            "minimum_python": "3.14",
            "package_file": "packages/sensor-release.zip",
            "sha256": self.package_hash,
            "rollout_percent": 5,
            "rollback_version": "2.2.1",
            "safety_review": "simulation-only-no-actuators",
            "device_id": "real-device-123",
        }
        path = self.root / "sensitive.json"
        path.write_text(json.dumps(data), encoding="utf-8")
        with self.assertRaises(ValueError):
            load_manifest(path)

    def test_large_first_rollout_is_rejected(self) -> None:
        manifest_path = write_demo_manifest(self.root / "large-rollout.json", self.package_hash, rollout_percent=50)
        with self.assertRaises(ValueError):
            load_manifest(manifest_path)

    def test_missing_rollback_is_rejected(self) -> None:
        data = {
            "version": "2.3.0",
            "target_model": "sim-sensor-v1",
            "minimum_python": "3.14",
            "package_file": "packages/sensor-release.zip",
            "sha256": self.package_hash,
            "rollout_percent": 5,
            "rollback_version": "",
            "safety_review": "simulation-only-no-actuators",
        }
        path = self.root / "missing-rollback.json"
        path.write_text(json.dumps(data), encoding="utf-8")
        with self.assertRaises(ValueError):
            load_manifest(path)

    def test_report_is_privacy_safe(self) -> None:
        report_path = demo(Path(".verification-temp/iot-month11-capstone-report/report.json"))
        text = report_path.read_text(encoding="utf-8").lower()
        self.assertIn("local simulation", text)
        self.assertNotIn("mqtt://", text)
        self.assertNotIn("192.168", text)
        self.assertNotIn("password", text)
        self.assertNotIn("real-device-123", text)


def main() -> None:
    parser = argparse.ArgumentParser(description="Run a local-only device release checklist.")
    parser.add_argument("--test", action="store_true", help="run deterministic unit tests")
    parser.add_argument("--report", default=".verification-temp/iot-month11-capstone/report.json")
    args = parser.parse_args()

    if args.test:
        unittest.main(argv=["device-release-checklist"], exit=False)
        return

    path = demo(Path(args.report))
    print(f"Wrote device release checklist report to {path}")


if __name__ == "__main__":
    main()
```

## ⚠️ Common Mistakes

- Treating this checklist as a real over-the-air update system.
- Running package code during release review.
- Extracting archives before inspection.
- Allowing manifests to contain real device IDs, URLs, hostnames, exact locations, tokens, passwords, or private keys.
- Approving broad rollout before a small dry run and health review.
- Forgetting that real deployment needs signed packages, secure transport, fleet authorization, monitoring, and rollback mechanics.

## 💡 Reminder

A checklist is a release gate. It should say no clearly when metadata, artifacts, rollout policy, rollback notes, or privacy rules are wrong.

## 🧼 Clean-Code Lens

- Keep validation, package checking, planning, reporting, fixture creation, and CLI wiring separate.
- Use relative paths for local artifacts and reports.
- Return structured results for tests and reports.
- Keep `--test` deterministic and hardware-free.

## 🧪 Practice Tasks

1. Add a `maximum_package_bytes` manifest field and enforce it in `check_package`.
2. Add a required `manifest.json` member inside the ZIP package.
3. Add a second-stage rollout plan that remains blocked until a fake health gate passes.
4. Draft a production-readiness note covering signatures, key rotation, secure transport, device identity, audit logs, staged rollout, monitoring, rollback, power loss, and hardware safety review.

## ✅ Knowledge Check

1. Which function rejects sensitive-looking manifest keys?
2. Why does the capstone inspect ZIP names without extracting the package?
3. What blocks a package whose bytes do not match the manifest?
4. Why does the dry-run plan include rollback information?
5. What must be added before this pattern becomes a real deployment system?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: reject_sensitive_keys, archive path safety, SHA-256 mismatch, rollback readiness, production update controls
  WATCH: confusing local checklist with OTA deployment
END

PRACTICE
BEGIN
  CONSIDER: package size limit, required ZIP member, health gate, production-readiness note
  WATCH: real devices, live URLs, shell commands, credentials, broad rollout, or actuator behavior
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: argparse](https://docs.python.org/3.14/library/argparse.html)
- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 documentation: hashlib](https://docs.python.org/3.14/library/hashlib.html)
- [Official Python 3.14 documentation: json](https://docs.python.org/3.14/library/json.html)
- [Official Python 3.14 documentation: pathlib](https://docs.python.org/3.14/library/pathlib.html)
- [Official Python 3.14 documentation: unittest](https://docs.python.org/3.14/library/unittest.html)
- [Official Python 3.14 documentation: zipfile](https://docs.python.org/3.14/library/zipfile.html)

## 🧭 Takeaways

- A release checklist turns deployment risk into explicit local checks.
- Manifest validation, artifact integrity, rollout policy, rollback readiness, and privacy-safe reporting are separate gates.
- The capstone is useful portfolio evidence because it is honest about what simulation can and cannot prove.
