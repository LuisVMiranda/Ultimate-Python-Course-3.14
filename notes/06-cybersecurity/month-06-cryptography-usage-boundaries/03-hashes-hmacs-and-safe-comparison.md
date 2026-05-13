# 03 - Hashes, HMACs, and Safe Comparison

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain the difference between a plain hash and a keyed HMAC.
- Create a token digest with `hmac` and `hashlib.sha256`.
- Compare submitted tokens with `hmac.compare_digest`.
- Avoid storing raw token values when a verifier is enough.
- Describe why file integrity hashes are not the same as authentication.

## 🧠 Layman Explanation

A plain hash is like a fingerprint of data. If the data changes, the fingerprint changes. But anyone can make a fingerprint of their own data.

An HMAC is more like a fingerprint stamped with a private office stamp. To create the same stamp, someone needs the shared secret key. That makes it useful for verifying tokens and messages.

> Mental model: a hash says "same bytes"; an HMAC says "same bytes and someone had the secret key."

## 🌍 Why This Matters

Many token systems do not need to decrypt stored values. They only need to check whether a token submitted later matches the one issued earlier. Storing a keyed digest reduces damage if a database snapshot leaks, because the attacker does not get the raw token.

This does not remove all risk. If the HMAC key leaks, the verifier is no longer trustworthy. Key storage, rotation, access control, and audit evidence still matter.

## 📚 Concept Walkthrough

| Concept | What It Proves | Requires Secret Key | Common Use |
|---|---|---:|---|
| SHA-256 hash | Bytes are unchanged | No | File integrity baseline |
| HMAC-SHA-256 | Bytes match and key holder produced digest | Yes | Token or webhook verification |
| Constant-time comparison | Comparison avoids early-exit timing clues | No | Signature and token digest checks |
| Encryption | Data can be recovered by someone with the key | Yes | Approved secrecy use cases |

Use HMAC verification for token records when you do not need to recover the raw token.

## 💻 Code Example

```python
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
```

The stored record contains a digest, not the raw token. Verification recomputes the digest and compares digest strings safely.

## ⚠️ Common Mistakes

- Calling a plain hash a signature.
- Using `==` in sensitive digest or signature verification paths.
- Using a short, hard-coded, or reused key across unrelated systems.
- Storing raw reset tokens because they are temporary.
- Treating a digest as harmless after the signing key leaks.
- Confusing HMAC token verification with password hashing.

## 💡 Reminder

HMAC protects integrity and authenticity for values checked with a shared secret. It does not hide the original message by itself.

## 🧼 Clean-Code Lens

- Put digest creation in one small function.
- Store the algorithm name with the verifier for future migrations.
- Validate key length at the boundary.
- Keep token IDs separate from raw token values.
- Use `compare_digest` for sensitive comparisons.

## 🧪 Practice Tasks

1. Add a `key_id` field to `StoredTokenVerifier`.
2. Write a function that refuses unknown digest algorithms.
3. Explain why the token ID may be logged but the raw token should not be logged.
4. Add a test case where a wrong token fails verification.
5. Draft a key-rotation checklist for this demo.

## ✅ Knowledge Check

1. What is the main difference between a hash and an HMAC?
2. Why store a token digest instead of the raw token?
3. Why use `hmac.compare_digest`?
4. What happens if the HMAC key leaks?
5. Why is HMAC verification not the same as password storage?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  CONSIDER: key, integrity, authenticity
END

CHECK 2
BEGIN
  CONSIDER: database leak, replay risk, verifier only
END

CHECK 3
BEGIN
  CONSIDER: timing behavior, sensitive equality
END

CHECK 4
BEGIN
  CONSIDER: forged digests, rotate key, revoke tokens
END

CHECK 5
BEGIN
  CONSIDER: user-chosen password, slow hash, salt, dedicated system
END
```

## 🔗 Resources

- [Python 3.14 `hmac`](https://docs.python.org/3.14/library/hmac.html)
- [Python 3.14 `hashlib`](https://docs.python.org/3.14/library/hashlib.html)
- [Python 3.14 `secrets`](https://docs.python.org/3.14/library/secrets.html)
- [OWASP Cryptographic Storage Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Cryptographic_Storage_Cheat_Sheet.html)

## 🧭 Takeaways

- Plain hashes and keyed HMACs solve different problems.
- Token systems often need verification, not reversible storage.
- Safe comparison and key handling are part of the design, not afterthoughts.
