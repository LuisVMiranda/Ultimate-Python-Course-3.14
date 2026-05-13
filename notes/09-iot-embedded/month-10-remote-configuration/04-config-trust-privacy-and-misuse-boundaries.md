# Config Trust, Privacy, And Misuse Boundaries

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why configuration trust matters.
- Verify a teaching HMAC signature for a local config package.
- Avoid logging secrets, identifiers, and network details.
- Describe what remote configuration must never be allowed to control casually.

## 🧠 Layman Explanation

If someone slides a note under your door saying "change the thermostat to maximum," you should not obey it just because it looks like a note. You need to know who sent it, whether it was changed, and whether the requested change is allowed.

> Key mental model: configuration is input, and input is untrusted until checked.

## 🌍 Why This Matters

Remote configuration can affect batteries, networks, reports, alarms, and sometimes physical behavior. Attackers, mistakes, stale systems, or broken pipelines can turn settings into incidents. Even in a local simulation, learners should practice not leaking secrets and not letting settings bypass safety review.

| Boundary | Safe teaching rule |
|---|---|
| Credentials | Never hard-code real secrets or print them |
| Device identity | Use demo labels instead of real serial numbers |
| Network location | Avoid real broker URLs, IP addresses, or hostnames |
| Actuators | Do not enable physical actions through beginner config |
| Trust checks | Treat signatures as integrity checks, not magic safety |

## 📚 Concept Walkthrough

This lesson uses HMAC, which is a keyed hash for message authentication. In production, key management is a serious security topic. Here, the key is a local teaching constant and must not be copied into real systems.

The example signs the canonical JSON form of a package. Then it verifies the signature before accepting the package for validation. Signature verification is only one layer. The values still need schema and range checks.

## 💻 Code Example

```python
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
```

## ⚠️ Common Mistakes

- Treating a valid signature as proof that every setting is safe.
- Copying demo keys, tokens, passwords, hostnames, or device identifiers into lessons, reports, or commits.
- Logging raw payloads that may include sensitive fields.
- Letting remote configuration disable validation, tests, authorization, or safety interlocks.
- Confusing integrity checks with authorization, audit policy, physical safety, or operator approval.

## 💡 Reminder

Trust checks answer "was this package changed?" Validation still answers "is this package safe to use?"

## 🧼 Clean-Code Lens

- Keep signing and validation as separate functions.
- Use `hmac.compare_digest` for signature comparison.
- Log only privacy-safe summaries.
- Keep demo keys visibly labeled as non-production teaching material.

## 🧪 Practice Tasks

1. Add a `config_id` field that uses a demo label instead of a real device ID.
2. Reject payloads that include suspicious keys such as `password`, `token`, or `private_key`.
3. Add a privacy note to the log message.
4. Write a checklist for replacing the demo key with real key-management practices.

## ✅ Knowledge Check

1. What does the HMAC signature help detect?
2. Why does the payload use a canonical JSON representation before signing?
3. Why should `hmac.compare_digest` be used for signature checks?
4. Why does a verified package still need validation?
5. Which details should never be printed in remote-config logs?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: tampering, stable bytes, timing-safe comparison, trust versus safety, secrets and identifiers
  WATCH: treating demo signing as production security
END

PRACTICE
BEGIN
  CONSIDER: demo labels, banned sensitive keys, redacted logs, key storage and rotation
  WATCH: committing real credentials
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: hmac](https://docs.python.org/3.14/library/hmac.html)
- [Official Python 3.14 documentation: hashlib](https://docs.python.org/3.14/library/hashlib.html)
- [Official Python 3.14 documentation: json](https://docs.python.org/3.14/library/json.html)
- [Official Python 3.14 documentation: secrets](https://docs.python.org/3.14/library/secrets.html)

## 🧭 Takeaways

- Remote configuration is untrusted input.
- Integrity checks and value validation solve different problems.
- Privacy-safe logs are part of secure device operations, not an afterthought.
