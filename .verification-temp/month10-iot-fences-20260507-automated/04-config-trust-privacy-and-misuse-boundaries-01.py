import hashlib
import hmac
import json
from dataclasses import dataclass
from typing import Any


DEMO_SIGNING_KEY = b"course-demo-key-not-for-production"


@dataclass(frozen=True)
class SignedConfig:
    payload: dict[str, Any]
    signature: str


def canonical_payload(payload: dict[str, Any]) -> bytes:
    return json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")


def sign_payload(payload: dict[str, Any], key: bytes = DEMO_SIGNING_KEY) -> str:
    return hmac.new(key, canonical_payload(payload), hashlib.sha256).hexdigest()


def verify_signed_config(package: SignedConfig, key: bytes = DEMO_SIGNING_KEY) -> bool:
    expected = sign_payload(package.payload, key)
    return hmac.compare_digest(expected, package.signature)


def redacted_log_message(package: SignedConfig, verified: bool) -> str:
    version = package.payload.get("version", "unknown")
    interval = package.payload.get("sample_interval_seconds", "unknown")
    status = "verified" if verified else "failed verification"
    return f"config version={version} interval={interval} status={status}"


def demo() -> None:
    payload = {"version": 2, "sample_interval_seconds": 30, "report_level": "normal"}
    signed = SignedConfig(payload=payload, signature=sign_payload(payload))
    tampered = SignedConfig(payload={**payload, "sample_interval_seconds": 1}, signature=signed.signature)

    for package in [signed, tampered]:
        verified = verify_signed_config(package)
        print(redacted_log_message(package, verified))


if __name__ == "__main__":
    demo()