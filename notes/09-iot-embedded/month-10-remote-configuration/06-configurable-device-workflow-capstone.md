# Configurable Device Workflow Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Combine schema validation, safe defaults, version checks, trust checks, rollback, reporting, and tests.
- Build a simulated configurable-device workflow that never touches real hardware or networks by default.
- Run deterministic tests for valid updates, unsafe values, stale versions, tampered packages, and report privacy.
- Explain what must change before connecting the pattern to real config servers or physical devices.

## 🧠 Layman Explanation

This capstone is a cautious settings desk for a simulated device. New settings must be newer, signed for the local demo, shaped correctly, inside safe limits, and harmless to apply. If they fail, the device keeps the last policy that already passed review.

> Key mental model: a configurable device should prefer boring safety over exciting surprises.

## 🌍 Why This Matters

Portfolio-ready IoT work should show more than "I can parse JSON." This project demonstrates defensive configuration handling, local-only simulation, privacy-aware reporting, deterministic tests, and honest boundaries before real fleet deployment.

| Capstone part | Professional habit |
|---|---|
| `DeviceConfig` | Make policy explicit |
| `validate_payload` | Treat outside config as untrusted |
| `sign_payload` and `verify_package` | Teach integrity checks separately from value safety |
| `ConfigManager` | Apply only newer known-good settings |
| `build_report` | Summarize decisions without leaking secrets |
| `--test` mode | Prove behavior without hardware or network access |

## 📚 Concept Walkthrough

The capstone has six layers:

1. A safe default configuration.
2. Local simulated packages standing in for a future server.
3. HMAC integrity checks using a demo-only key.
4. Schema and policy validation.
5. Version-aware application with known-good rollback.
6. A privacy-safe report and deterministic tests.

This is still not a production updater. Real systems need authentication, authorization, key rotation, transport security, fleet rollout policy, audit logs, monitoring, and hardware safety review.

## 💻 Code Example

```python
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
```

## ⚠️ Common Mistakes

- Treating this local HMAC demo as complete production security.
- Allowing remote configuration to enable actuator commands, disable validation, or change code execution.
- Applying a package before signature and schema checks finish.
- Logging raw payloads that may contain credentials, hostnames, device IDs, or exact locations.
- Forgetting that real rollouts need monitoring, audit trails, staged deployment, and operator rollback plans.

## 💡 Reminder

A remote-config workflow is trustworthy only when every layer says yes: integrity, schema, policy, version, application, and review.

## 🧼 Clean-Code Lens

- Keep signing, validation, application, and reporting separate.
- Use explicit safe defaults and last-known-good rollback.
- Keep demo output local and privacy-safe.
- Use deterministic tests before considering real servers, credentials, fleets, or hardware.

## 🧪 Practice Tasks

1. Add a `temperature_alert_celsius` setting with validation and tests.
2. Add a `minimum_supported_version` rule to reject very old configs.
3. Add a report field listing ignored versions.
4. Draft a production-readiness checklist covering authentication, authorization, key rotation, TLS, staged rollout, monitoring, retention, actuator safety, and rollback approval.

## ✅ Knowledge Check

1. Which function rejects sensitive-looking payload keys?
2. Why does the capstone verify the package before validating values?
3. Why does a verified package still need schema and range checks?
4. What keeps a bad update from replacing the known-good policy?
5. What must be added before this pattern connects to real devices or config servers?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: reject_sensitive_keys, integrity before trust, verification versus validation, last_known_good rollback, production controls
  WATCH: treating local simulation as deployment approval
END

PRACTICE
BEGIN
  CONSIDER: threshold field, version floor, ignored-version report, security and rollout checklist
  WATCH: adding live broker, credentials, GPIO, shell commands, or real device IDs
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: argparse](https://docs.python.org/3.14/library/argparse.html)
- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 documentation: hmac](https://docs.python.org/3.14/library/hmac.html)
- [Official Python 3.14 documentation: hashlib](https://docs.python.org/3.14/library/hashlib.html)
- [Official Python 3.14 documentation: json](https://docs.python.org/3.14/library/json.html)
- [Official Python 3.14 documentation: pathlib](https://docs.python.org/3.14/library/pathlib.html)
- [Official Python 3.14 documentation: unittest](https://docs.python.org/3.14/library/unittest.html)

## 🧭 Takeaways

- A configurable device workflow should reject unsafe updates by default.
- Integrity checks, schema validation, version checks, and rollback each solve a different problem.
- Local simulation and deterministic tests make the project useful without pretending it is production fleet security.
