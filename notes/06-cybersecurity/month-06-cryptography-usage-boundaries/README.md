# Month 06: Cryptography Usage Boundaries

## 🎯 Month Goal

By the end of this month, learners can explain where cryptography helps, where it does not help, which Python standard-library tools are appropriate for beginner defensive work, and how to build a **secure token handling demo** without inventing custom encryption.

## 🗓️ Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Cryptography mental models and misuse boundaries | Explain hashing, signing, tokens, encryption, and key handling without overclaiming. |
| 2 | Secure randomness and token generation | Generate hard-to-guess tokens with `secrets` and safe metadata. |
| 3 | Hashes, HMACs, and safe comparison | Distinguish integrity checks from authentication and use constant-time comparison. |
| 4 | Secret lifecycle, expiration policy, and capstone | Build and test a local secure token handling demo with redacted reports. |

## 📚 Lessons

1. `01-cryptography-mental-models-and-misuse-boundaries.md`
2. `02-secure-randomness-and-token-generation.md`
3. `03-hashes-hmacs-and-safe-comparison.md`
4. `04-secrets-lifecycle-storage-and-redaction.md`
5. `05-token-policy-validation-and-expiration.md`
6. `06-secure-token-handling-demo-capstone.md`

## 🧪 Capstone

Build a **secure token handling demo** command-line tool that can:

- Generate URL-safe reset tokens with `secrets`.
- Store only a keyed digest of each token, not the raw token.
- Verify submitted tokens with `hmac.compare_digest`.
- Enforce expiration, purpose, and one-time-use rules.
- Write redacted JSON and Markdown audit reports.
- Include `unittest` coverage for generation, verification, expiration, replay prevention, redaction, and malformed input.

## 🧼 Quality Gates

- Learner can explain why `random` is not appropriate for security tokens.
- Learner can distinguish hashing, password hashing, HMAC signing, encoding, and encryption.
- Learner avoids custom cryptographic algorithms and avoids reversible password storage.
- Learner treats tokens, keys, digests, reset links, audit files, and logs as sensitive.
- Learner tests token verification without weakening randomness in production code.

## 🔗 Core References

- [Python 3.14 `secrets`](https://docs.python.org/3.14/library/secrets.html)
- [Python 3.14 `hmac`](https://docs.python.org/3.14/library/hmac.html)
- [Python 3.14 `hashlib`](https://docs.python.org/3.14/library/hashlib.html)
- [Python 3.14 `getpass`](https://docs.python.org/3.14/library/getpass.html)
- [OWASP Cryptographic Storage Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Cryptographic_Storage_Cheat_Sheet.html)
- [OWASP Secrets Management Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html)
