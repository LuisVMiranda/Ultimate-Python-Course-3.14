# 01 - Cryptography Mental Models and Misuse Boundaries

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain cryptography in everyday defensive terms.
- Distinguish encoding, hashing, HMAC signing, password hashing, and encryption.
- Identify beginner mistakes that make cryptographic code unsafe.
- Decide when to use Python standard-library helpers and when to rely on approved platform services.
- Describe ethical and legal boundaries for security examples.

## 🧠 Layman Explanation

Cryptography is not magic secrecy dust. It is a set of tools for specific jobs: making values hard to guess, proving that data was not changed, proving that a message came from someone with a shared secret, and sometimes hiding readable data from people who should not see it.

The risky part is that many cryptographic tools look similar from far away. A hash, an encoded string, and encrypted text can all look like random characters. They do very different jobs.

> Mental model: choose the security tool by the promise you need to make, not by how scrambled the output looks.

## 🌍 Why This Matters

Real teams lose data when developers use the wrong primitive for the job. Common failures include storing passwords with plain SHA-256, generating reset links with predictable randomness, logging raw tokens, inventing custom encryption, and comparing signatures in ways that leak timing clues.

Professional Python developers are not expected to become cryptographers before building useful software. They are expected to know their limits, use vetted APIs, keep secrets out of logs, and ask for expert review before handling high-risk data.

## 📚 Concept Walkthrough

| Tool | Plain Meaning | Good Use | Dangerous Misuse |
|---|---|---|---|
| Encoding | Change representation | Store bytes as text with Base64 | Pretend encoded data is secret |
| Hashing | One-way fingerprint | File integrity checks | Store passwords with a fast unsalted hash |
| Password hashing | Slow password verifier | Store password verifiers | Build your own password storage scheme |
| HMAC | Keyed integrity proof | Verify a token or webhook body | Use a weak or hard-coded secret |
| Encryption | Reversible secrecy with a key | Protect approved sensitive data | Invent a cipher or lose key rotation evidence |
| Secure randomness | Hard-to-guess values | Reset tokens, CSRF tokens | Use `random` for security tokens |

This month focuses on safe beginner boundaries: secure token generation, keyed digests, safe comparison, expiration, and redacted evidence. It does not teach custom encryption or offensive testing.

## 💻 Code Example

```python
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
```

This example does not perform cryptography yet. It models the first professional habit: decide what security promise is needed before choosing an API.

## ⚠️ Common Mistakes

- Treating Base64, hex, or URL encoding as encryption.
- Hashing passwords with one fast SHA-256 call.
- Using `random`, timestamps, or database IDs for reset tokens.
- Storing raw tokens when a digest is enough for future verification.
- Writing custom encryption because it feels educational.
- Logging secrets during debugging and forgetting to remove them.

## 💡 Reminder

Cryptographic output that looks complicated is not automatically safe. Safety comes from the right primitive, the right key handling, and the right operational boundary.

## 🧼 Clean-Code Lens

- Name functions after the security promise, such as `create_reset_token`, not vague names like `encrypt_value`.
- Keep token generation, storage, verification, and reporting separate.
- Reject unsupported use cases explicitly instead of silently guessing.
- Keep examples local and authorized.
- Document what the code does not promise.

## 🧪 Practice Tasks

1. Add a `webhook_signature` decision to the example.
2. Write one sentence explaining why encoding is not secrecy.
3. Review a fake design that stores reset tokens in plaintext and list two risks.
4. Create a table that maps three business needs to safe cryptographic boundaries.
5. Write a short handoff note for a security reviewer before adding encryption to a product.

## ✅ Knowledge Check

1. Why is choosing the security promise more important than choosing the output format?
2. What is the difference between hashing and encryption?
3. Why is fast hashing usually wrong for password storage?
4. Why should beginners avoid custom encryption algorithms?
5. What makes reset tokens different from ordinary random-looking IDs?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  CONSIDER: need, threat, primitive, false promise
END

CHECK 2
BEGIN
  CONSIDER: one-way fingerprint, reversible secrecy, key
END

CHECK 3
BEGIN
  CONSIDER: guessing attacks, salt, slow verifier, approved framework
END

CHECK 4
BEGIN
  CONSIDER: peer review, edge cases, broken assumptions, vetted APIs
END

CHECK 5
BEGIN
  CONSIDER: unpredictable, temporary, sensitive, one-time use
END
```

## 🔗 Resources

- [Python 3.14 `secrets`](https://docs.python.org/3.14/library/secrets.html)
- [Python 3.14 `hmac`](https://docs.python.org/3.14/library/hmac.html)
- [Python 3.14 `hashlib`](https://docs.python.org/3.14/library/hashlib.html)
- [OWASP Cryptographic Storage Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Cryptographic_Storage_Cheat_Sheet.html)

## 🧭 Takeaways

- Cryptography starts with a precise security promise.
- Encoding, hashing, signing, password hashing, and encryption are different tools.
- Safe beginner cryptography means using vetted APIs and refusing unsupported promises.
