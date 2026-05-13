# Password Storage And Login Flow

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why raw passwords must not be stored.
- Create a salted password hash with Python's standard library.
- Verify a login attempt without revealing which part failed.
- Separate password hashing from route-handling code.
- Identify limits of a learning password system.

## 🧠 Layman Explanation

Storing a raw password is like keeping every house key in a glass box. A password hash is more like storing a one-way fingerprint of the key. You can check whether a new key matches the fingerprint, but you should not be able to rebuild the original key from the stored value.

> Key mental model: the app should remember how to verify a password, not the password itself.

A salt is random extra data mixed into the password before hashing. It means two users with the same password should still have different stored hashes.

## 🌍 Why This Matters

Password databases are high-value targets. If a developer stores raw passwords, one database leak becomes an immediate account takeover problem across every place where learners reused that password. Professional systems use slow password-hashing algorithms, salts, rate limits, breach monitoring, reset flows, and careful operational controls.

The standard library gives you `hashlib.pbkdf2_hmac()` for learning the concept. Many production Python systems use specialized password-hashing libraries such as Argon2 or bcrypt through well-reviewed packages and framework integrations.

## 📚 Concept Walkthrough

| Piece | Meaning | Safe Habit |
|---|---|---|
| Password | Secret the user knows | Never log it. |
| Salt | Random bytes stored beside the hash | Generate a new salt for each password. |
| KDF | Key derivation function that slows guessing | Use many iterations and review current guidance. |
| Password record | Stored verification material | Store algorithm, iterations, salt, and hash. |
| Login result | Generic success or failure | Do not reveal whether the email or password failed. |

| Bad Storage | Better Storage |
|---|---|
| `password = "hunter2"` | `algorithm`, `iterations`, `salt`, `password_hash` |
| Same password creates same stored value | Same password creates different salted hashes |
| Database leak exposes direct credentials | Database leak still requires expensive guessing |

## 💻 Code Example

This helper demonstrates salted password hashing with `hashlib.pbkdf2_hmac()`. It is intentionally small and testable. The iteration count is a teaching value; real systems should review current security guidance and performance targets.

```python
from dataclasses import dataclass
from hashlib import pbkdf2_hmac
import hmac
import secrets


ALGORITHM = "sha256"
ITERATIONS = 260_000
SALT_BYTES = 16


@dataclass(frozen=True)
class PasswordRecord:
    algorithm: str
    iterations: int
    salt_hex: str
    hash_hex: str


def hash_password(password: str) -> PasswordRecord:
    if len(password) < 12:
        raise ValueError("Password must be at least 12 characters.")

    salt = secrets.token_bytes(SALT_BYTES)
    password_hash = pbkdf2_hmac(
        ALGORITHM,
        password.encode("utf-8"),
        salt,
        ITERATIONS,
    )
    return PasswordRecord(
        algorithm=ALGORITHM,
        iterations=ITERATIONS,
        salt_hex=salt.hex(),
        hash_hex=password_hash.hex(),
    )


def verify_password(password: str, record: PasswordRecord) -> bool:
    salt = bytes.fromhex(record.salt_hex)
    expected_hash = bytes.fromhex(record.hash_hex)
    actual_hash = pbkdf2_hmac(
        record.algorithm,
        password.encode("utf-8"),
        salt,
        record.iterations,
    )
    return hmac.compare_digest(actual_hash, expected_hash)


stored = hash_password("correct horse battery staple")
print(verify_password("correct horse battery staple", stored))
print(verify_password("wrong password value", stored))
```

The verification uses `hmac.compare_digest()` so the comparison is designed to avoid normal content-based short-circuit behavior.

## 🧩 Login Flow Shape

```python
from dataclasses import dataclass


@dataclass(frozen=True)
class Account:
    user_id: int
    email: str
    password_record: PasswordRecord


def authenticate(email: str, password: str, accounts: dict[str, Account]) -> Account | None:
    normalized_email = email.strip().lower()
    account = accounts.get(normalized_email)
    if account is None:
        return None
    if not verify_password(password, account.password_record):
        return None
    return account
```

The route handler can call `authenticate()` and show one generic message: "Invalid email or password." The helper does not print, log, redirect, or set cookies. That separation keeps it easy to test.

## ⚠️ Common Mistakes

- Storing raw passwords, reversible encrypted passwords, or passwords in logs.
- Reusing one global salt for every user.
- Using fast plain hashes such as one round of SHA-256 for passwords.
- Comparing password hashes with `==`.
- Returning login messages that help attackers discover which emails are registered.
- Forgetting rate limits and account lockout thinking in production planning.

## 💡 Reminder

Password verification is a boundary: keep it small, boring, tested, and isolated from page rendering.

## 🧼 Clean-Code Lens

- Put password helpers in their own module.
- Store algorithm metadata so future upgrades are possible.
- Normalize emails consistently before lookup.
- Return `Account | None` from authentication instead of raising for ordinary login failure.
- Use generic external errors and safe internal observability later.

## 🧪 Practice Tasks

1. Add a `needs_rehash()` helper that returns `True` when a record uses fewer than the current iteration count.
2. Create two password records from the same password and confirm their salts differ.
3. Write an `authenticate()` example that returns `None` for an unknown email and for a wrong password.
4. Draft the user-facing login error message without revealing which field failed.

## ✅ Knowledge Check

1. Why should passwords be salted before hashing?
2. Why is `pbkdf2_hmac()` more appropriate for this lesson than a single SHA-256 hash?
3. What does `hmac.compare_digest()` protect against?
4. Why should a login form use a generic failure message?
5. What should production systems add beyond this local learning helper?

## 🔑 Answer-Key Pointers

```text
PRACTICE
BEGIN
  CONSIDER: iteration metadata, unique salts, Account lookup, generic message
  WATCH: no raw password storage, no full solution beside task
END

KNOWLEDGE CHECK
BEGIN
  USE: unique salt, slow guessing, timing-aware compare, account enumeration
  ADD: rate limits, HTTPS, password reset, mature hashing library
END
```

## 🔗 Resources

- [Official Python `hashlib` documentation](https://docs.python.org/3.14/library/hashlib.html)
- [Official Python `secrets` documentation](https://docs.python.org/3.14/library/secrets.html)
- [Official Python `hmac` documentation](https://docs.python.org/3.14/library/hmac.html)
- [OWASP Password Storage Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html)
- [OWASP Authentication Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html)

## 🧭 Takeaways

- Store salted password hashes, never raw passwords.
- Use a slow verification function so guessing is expensive.
- Keep authentication helpers separate from web handlers.
- Generic login failures reduce account-enumeration clues.
