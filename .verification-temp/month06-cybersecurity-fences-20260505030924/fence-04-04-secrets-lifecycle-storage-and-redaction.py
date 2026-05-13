from __future__ import annotations

import os
import re
from dataclasses import dataclass


TOKEN_PATTERN = re.compile(r"(?i)(token|api_key|secret|password)=([A-Za-z0-9._~+/=-]+)")


@dataclass(frozen=True)
class DemoKey:
    key_id: str
    value: bytes


def load_demo_hmac_key() -> DemoKey:
    key_id = os.environ.get("TRAINING_HMAC_KEY_ID", "training-key-v1")
    raw_key = os.environ.get("TRAINING_HMAC_KEY")
    if raw_key is None:
        raw_key = "training-demo-key-that-is-not-for-real-systems-0001"
    if len(raw_key.encode("utf-8")) < 32:
        raise ValueError("TRAINING_HMAC_KEY must be at least 32 bytes for this demo")
    return DemoKey(key_id=key_id, value=raw_key.encode("utf-8"))


def redact_secret_text(text: str) -> str:
    redacted = TOKEN_PATTERN.sub(lambda match: f"{match.group(1)}=[REDACTED]", text)
    if len(redacted) > 300:
        return redacted[:300] + "...[TRUNCATED]"
    return redacted


def audit_line(action: str, key: DemoKey, detail: str) -> str:
    allowed_actions = {"issued", "verified", "expired", "revoked"}
    if action not in allowed_actions:
        raise ValueError("unsupported audit action")
    safe_detail = redact_secret_text(detail)
    return f"action={action} key_id={key.key_id} detail={safe_detail}"


if __name__ == "__main__":
    demo_key = load_demo_hmac_key()
    print(audit_line("issued", demo_key, "token=abc123 email=learner@example.com"))
