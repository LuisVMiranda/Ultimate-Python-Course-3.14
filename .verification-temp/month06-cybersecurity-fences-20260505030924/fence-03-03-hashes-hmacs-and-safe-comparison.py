from __future__ import annotations

import hashlib
import hmac
import secrets
from dataclasses import dataclass


@dataclass(frozen=True)
class StoredTokenVerifier:
    token_id: str
    digest: str
    algorithm: str = "hmac-sha256"


def create_token_digest(token: str, key: bytes) -> str:
    if not token:
        raise ValueError("token is required")
    if len(key) < 32:
        raise ValueError("training key must be at least 32 bytes")
    return hmac.new(key, token.encode("utf-8"), hashlib.sha256).hexdigest()


def issue_verifier(key: bytes) -> tuple[str, StoredTokenVerifier]:
    token = secrets.token_urlsafe(32)
    token_id = secrets.token_hex(8)
    verifier = StoredTokenVerifier(token_id=token_id, digest=create_token_digest(token, key))
    return token, verifier


def verify_submitted_token(submitted_token: str, verifier: StoredTokenVerifier, key: bytes) -> bool:
    candidate_digest = create_token_digest(submitted_token, key)
    return hmac.compare_digest(candidate_digest, verifier.digest)


if __name__ == "__main__":
    demo_key = b"training-demo-key-that-is-at-least-32-bytes"
    raw_token, stored = issue_verifier(demo_key)
    print(f"Token to deliver once: {raw_token}")
    print(f"Stored digest only: {stored.digest[:12]}...")
    print(f"Verification works: {verify_submitted_token(raw_token, stored, demo_key)}")
