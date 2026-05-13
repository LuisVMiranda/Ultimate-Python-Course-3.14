from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class CryptoDecision:
    need: str
    safe_default: str
    avoid: str


DECISIONS = {
    "reset_token": CryptoDecision(
        need="Create a value that attackers cannot guess.",
        safe_default="Use secrets.token_urlsafe() and store only a keyed digest.",
        avoid="Do not use random, timestamps, usernames, or sequential IDs.",
    ),
    "file_integrity": CryptoDecision(
        need="Notice whether a local file changed.",
        safe_default="Use hashlib.sha256() over bytes you are authorized to inspect.",
        avoid="Do not call a hash encrypted data or proof of authorship.",
    ),
    "signed_message": CryptoDecision(
        need="Confirm a message came from someone with a shared secret.",
        safe_default="Use hmac.new(..., hashlib.sha256) and hmac.compare_digest().",
        avoid="Do not compare signatures with == in sensitive verification paths.",
    ),
    "password_storage": CryptoDecision(
        need="Store evidence that a future password attempt matches.",
        safe_default="Use an approved password hashing system from your framework or security team.",
        avoid="Do not store plaintext passwords or fast unsalted hashes.",
    ),
}


def explain_decision(kind: str) -> str:
    try:
        decision = DECISIONS[kind]
    except KeyError as exc:
        raise ValueError(f"unsupported training decision: {kind}") from exc
    return f"Need: {decision.need}\nUse: {decision.safe_default}\nAvoid: {decision.avoid}"


if __name__ == "__main__":
    print(explain_decision("reset_token"))
