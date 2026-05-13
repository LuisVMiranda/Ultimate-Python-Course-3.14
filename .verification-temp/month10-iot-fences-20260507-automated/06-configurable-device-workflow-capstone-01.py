import argparse
import hashlib
import hmac
import json
import unittest
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any


DEMO_SIGNING_KEY = b"course-demo-key-not-for-production"


@dataclass(frozen=True)
class DeviceConfig:
    version: int
    sample_interval_seconds: int
    max_cached_readings: int
    report_level: str
    allow_actuator_commands: bool


SAFE_DEFAULT_CONFIG = DeviceConfig(
    version=1,
    sample_interval_seconds=60,
    max_cached_readings=100,
    report_level="summary",
    allow_actuator_commands=False,
)


@dataclass(frozen=True)
class SignedPackage:
    payload: dict[str, Any]
    signature: str


@dataclass(frozen=True)
class ConfigDecision:
    status: str
    reason: str
    version: int | None = None


class FakeConfigSource:
    def __init__(self, packages: list[SignedPackage | None]) -> None:
        self._packages = packages
        self._index = 0

    def fetch_latest(self) -> SignedPackage | None:
        if self._index >= len(self._packages):
            return None
        package = self._packages[self._index]
        self._index += 1
        return package


@dataclass
class ConfigManager:
    active: DeviceConfig = SAFE_DEFAULT_CONFIG
    last_known_good: DeviceConfig = SAFE_DEFAULT_CONFIG
    decisions: list[ConfigDecision] = field(default_factory=list)

    def poll_once(self, source: FakeConfigSource) -> ConfigDecision:
        package = source.fetch_latest()
        if package is None:
            return self._record("ignored", "no update available", self.active.version)

        if not verify_package(package):
            self.active = self.last_known_good
            return self._record("rejected", "package failed integrity check", None)

        try:
            candidate = validate_payload(package.payload)
        except (KeyError, TypeError, ValueError) as exc:
            self.active = self.last_known_good
            return self._record("rejected", str(exc), package.payload.get("version"))

        if candidate.version <= self.active.version:
            return self._record("ignored", "config is not newer than active config", candidate.version)

        self.active = candidate
        self.last_known_good = candidate
        return self._record("applied", "new config applied", candidate.version)

    def _record(self, status: str, reason: str, version: int | None) -> ConfigDecision:
        decision = ConfigDecision(status, reason, version)
        self.decisions.append(decision)
        return decision


def canonical_payload(payload: dict[str, Any]) -> bytes:
    return json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")


def sign_payload(payload: dict[str, Any], key: bytes = DEMO_SIGNING_KEY) -> str:
    return hmac.new(key, canonical_payload(payload), hashlib.sha256).hexdigest()


def make_package(payload: dict[str, Any]) -> SignedPackage:
    return SignedPackage(payload=payload, signature=sign_payload(payload))


def verify_package(package: SignedPackage, key: bytes = DEMO_SIGNING_KEY) -> bool:
    expected = sign_payload(package.payload, key)
    return hmac.compare_digest(expected, package.signature)


def parse_bool(value: Any) -> bool:
    if isinstance(value, bool):
        return value
    if isinstance(value, str):
        normalized = value.strip().lower()
        if normalized in {"true", "yes", "1"}:
            return True
        if normalized in {"false", "no", "0"}:
            return False
    raise ValueError("expected a Boolean value")


def reject_sensitive_keys(payload: dict[str, Any]) -> None:
    banned_fragments = ("password", "secret", "token", "private_key", "broker_url", "ip_address")
    for key in payload:
        lowered = str(key).lower()
        if any(fragment in lowered for fragment in banned_fragments):
            raise ValueError("payload contains sensitive-looking keys")


def validate_payload(payload: dict[str, Any]) -> DeviceConfig:
    reject_sensitive_keys(payload)
    required = {"version", "sample_interval_seconds", "max_cached_readings", "report_level", "allow_actuator_commands"}
    missing = required.difference(payload)
    if missing:
        raise ValueError(f"missing required keys: {sorted(missing)}")

    config = DeviceConfig(
        version=int(payload["version"]),
        sample_interval_seconds=int(payload["sample_interval_seconds"]),
        max_cached_readings=int(payload["max_cached_readings"]),
        report_level=str(payload["report_level"]).strip().lower(),
        allow_actuator_commands=parse_bool(payload["allow_actuator_commands"]),
    )

    if config.version < SAFE_DEFAULT_CONFIG.version:
        raise ValueError("config version cannot move backward from the default")
    if not 5 <= config.sample_interval_seconds <= 3600:
        raise ValueError("sample interval must be between 5 seconds and 1 hour")
    if not 1 <= config.max_cached_readings <= 10_000:
        raise ValueError("max cached readings must be positive and bounded")
    if config.report_level not in {"summary", "normal", "debug"}:
        raise ValueError("unsupported report level")
    if config.allow_actuator_commands:
        raise ValueError("remote config cannot enable actuator commands in this capstone")

    return config


def build_report(manager: ConfigManager) -> dict[str, object]:
    counts: dict[str, int] = {}
    for decision in manager.decisions:
        counts[decision.status] = counts.get(decision.status, 0) + 1
    return {
        "device_label": "demo-device",
        "active_config": asdict(manager.active),
        "decision_counts": counts,
        "decision_reasons": [decision.reason for decision in manager.decisions],
        "privacy_note": "Local simulation only; no real device IDs, broker URLs, IP addresses, serial ports, exact locations, tokens, or credentials.",
        "safety_note": "Passing these tests does not approve real hardware, fleet rollout, key management, or actuator behavior.",
    }


def write_report(report: dict[str, object], path: Path) -> Path:
    if path.is_absolute():
        raise ValueError("report path must be relative for this local demo")
    lower_path = str(path).lower()
    banned = ["password", "secret", "token", "broker", "192.168", "serial", "real-device"]
    if any(fragment in lower_path for fragment in banned):
        raise ValueError("report path contains sensitive-looking text")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    return path


def demo(report_path: Path) -> Path:
    valid_v2 = {"version": 2, "sample_interval_seconds": 30, "max_cached_readings": 250, "report_level": "normal", "allow_actuator_commands": False}
    stale_v2 = {"version": 2, "sample_interval_seconds": 45, "max_cached_readings": 250, "report_level": "normal", "allow_actuator_commands": False}
    unsafe_v3 = {"version": 3, "sample_interval_seconds": 1, "max_cached_readings": 250, "report_level": "normal", "allow_actuator_commands": False}
    valid_v4 = {"version": 4, "sample_interval_seconds": 120, "max_cached_readings": 500, "report_level": "summary", "allow_actuator_commands": False}

    tampered = make_package(valid_v4)
    tampered = SignedPackage(payload={**tampered.payload, "sample_interval_seconds": 2}, signature=tampered.signature)

    manager = ConfigManager()
    source = FakeConfigSource([
        make_package(valid_v2),
        make_package(stale_v2),
        make_package(unsafe_v3),
        tampered,
        make_package(valid_v4),
        None,
    ])
    for _ in range(6):
        manager.poll_once(source)
    return write_report(build_report(manager), report_path)


class ConfigurableDeviceWorkflowTests(unittest.TestCase):
    def test_valid_update_is_applied(self) -> None:
        manager = ConfigManager()
        payload = {"version": 2, "sample_interval_seconds": 30, "max_cached_readings": 250, "report_level": "normal", "allow_actuator_commands": False}
        decision = manager.poll_once(FakeConfigSource([make_package(payload)]))
        self.assertEqual(decision.status, "applied")
        self.assertEqual(manager.active.version, 2)

    def test_stale_update_is_ignored(self) -> None:
        manager = ConfigManager(active=DeviceConfig(3, 45, 100, "normal", False), last_known_good=DeviceConfig(3, 45, 100, "normal", False))
        payload = {"version": 2, "sample_interval_seconds": 30, "max_cached_readings": 250, "report_level": "normal", "allow_actuator_commands": False}
        decision = manager.poll_once(FakeConfigSource([make_package(payload)]))
        self.assertEqual(decision.status, "ignored")
        self.assertEqual(manager.active.version, 3)

    def test_unsafe_interval_rolls_back_to_known_good(self) -> None:
        known_good = DeviceConfig(2, 30, 100, "normal", False)
        manager = ConfigManager(active=known_good, last_known_good=known_good)
        payload = {"version": 3, "sample_interval_seconds": 1, "max_cached_readings": 250, "report_level": "normal", "allow_actuator_commands": False}
        decision = manager.poll_once(FakeConfigSource([make_package(payload)]))
        self.assertEqual(decision.status, "rejected")
        self.assertEqual(manager.active, known_good)

    def test_tampered_package_is_rejected(self) -> None:
        payload = {"version": 2, "sample_interval_seconds": 30, "max_cached_readings": 250, "report_level": "normal", "allow_actuator_commands": False}
        package = make_package(payload)
        tampered = SignedPackage(payload={**payload, "sample_interval_seconds": 1}, signature=package.signature)
        manager = ConfigManager()
        decision = manager.poll_once(FakeConfigSource([tampered]))
        self.assertEqual(decision.status, "rejected")
        self.assertEqual(manager.active, SAFE_DEFAULT_CONFIG)

    def test_sensitive_keys_are_rejected(self) -> None:
        payload = {"version": 2, "sample_interval_seconds": 30, "max_cached_readings": 250, "report_level": "normal", "allow_actuator_commands": False, "broker_url": "mqtt://example.invalid"}
        manager = ConfigManager()
        decision = manager.poll_once(FakeConfigSource([make_package(payload)]))
        self.assertEqual(decision.status, "rejected")

    def test_report_omits_sensitive_details(self) -> None:
        path = demo(Path(".verification-temp/iot-month10-capstone-tests/report.json"))
        text = path.read_text(encoding="utf-8").lower()
        self.assertIn("local simulation", text)
        self.assertNotIn("password", text)
        self.assertNotIn("mqtt://", text)
        self.assertNotIn("192.168", text)
        self.assertNotIn("room 101", text)


def main() -> None:
    parser = argparse.ArgumentParser(description="Run a simulated configurable-device workflow.")
    parser.add_argument("--test", action="store_true", help="run deterministic unit tests")
    parser.add_argument("--report", default=".verification-temp/iot-month10-capstone/report.json")
    args = parser.parse_args()

    if args.test:
        unittest.main(argv=["configurable-device-workflow"], exit=False)
        return

    path = demo(Path(args.report))
    print(f"Wrote configurable-device workflow report to {path}")


if __name__ == "__main__":
    main()