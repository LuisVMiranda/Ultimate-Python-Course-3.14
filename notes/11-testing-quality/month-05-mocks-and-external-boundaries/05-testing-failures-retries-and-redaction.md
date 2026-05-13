# Testing Failures, Retries, And Redaction

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Test timeout and retry behavior without sleeping or using a real network.
- Use `side_effect` to simulate changing outcomes.
- Redact sensitive values from raised errors.
- Review retry tests for race-prone or flaky patterns.

## 🧠 Layman Explanation

A retry is like knocking on a door again after nobody answers the first time. A good program does not knock forever, does not shout private information down the hallway, and tells the user what happened in a calm way.

Tests can practice those door knocks with prepared fake failures.

> Key mental model: retry tests should control the sequence of failures and successes without depending on real time.

## 🌍 Why This Matters

External systems fail. Networks time out, services return temporary errors, and credentials expire. A professional codebase tests those paths before production users find them.

But retry tests can become flaky if they rely on actual sleep calls or real services. Use controlled fake collaborators and keep timing separate from the decision logic.

## 📚 Concept Walkthrough

| Concern | Good Test Strategy | Risky Test Strategy |
|---|---|---|
| Timeout | mock raises `TimeoutError` | wait for a real timeout |
| Retry success | side effect fails, then succeeds | depend on real service recovery |
| Retry exhaustion | side effect always fails | infinite loop or long sleep |
| Secrets | assert redacted message | compare full token or password |
| Backoff | test calculated delay separately | sleep during unit tests |

This lesson keeps retry logic small and does not use real waiting.

## 💻 Code Example

Save this as `test_retry_redaction.py`. Run it with `python test_retry_redaction.py` or `pytest test_retry_redaction.py`.

```python
from __future__ import annotations

from dataclasses import dataclass
from unittest.mock import Mock

import pytest


class ProfileTransport:
    def get_profile(self, user_id: str, token: str) -> dict[str, object]:
        raise NotImplementedError


class ProfileClientError(RuntimeError):
    pass


@dataclass(frozen=True)
class Profile:
    user_id: str
    display_name: str


def redact_token(token: str) -> str:
    if len(token) <= 4:
        return "****"
    return token[:2] + "****" + token[-2:]


def load_profile(
    user_id: str,
    *,
    token: str,
    transport: ProfileTransport,
    attempts: int = 2,
) -> Profile:
    if attempts < 1:
        raise ValueError("attempts must be at least 1")
    if not token:
        raise ValueError("token is required")

    last_error: Exception | None = None
    for _attempt in range(1, attempts + 1):
        try:
            payload = transport.get_profile(user_id, token)
            if payload.get("user_id") != user_id:
                raise ProfileClientError("profile response user_id mismatch")
            return Profile(user_id=user_id, display_name=str(payload["display_name"]))
        except TimeoutError as exc:
            last_error = exc

    safe_token = redact_token(token)
    raise ProfileClientError(
        f"profile request timed out after {attempts} attempt(s); token={safe_token}"
    ) from last_error


def test_retries_after_timeout_then_returns_profile() -> None:
    transport = Mock(spec_set=ProfileTransport)
    transport.get_profile.side_effect = [
        TimeoutError("temporary timeout"),
        {"user_id": "U-1", "display_name": "Case Reviewer"},
    ]

    result = load_profile(
        "U-1",
        token="abc12345",
        transport=transport,
        attempts=2,
    )

    assert result == Profile(user_id="U-1", display_name="Case Reviewer")
    assert transport.get_profile.call_count == 2


def test_redacts_token_when_retries_are_exhausted() -> None:
    transport = Mock(spec_set=ProfileTransport)
    transport.get_profile.side_effect = TimeoutError("temporary timeout")

    with pytest.raises(ProfileClientError) as error:
        load_profile(
            "U-1",
            token="abc12345",
            transport=transport,
            attempts=2,
        )

    message = str(error.value)
    assert "ab****45" in message
    assert "abc12345" not in message
    assert transport.get_profile.call_count == 2


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__]))
```

`side_effect` lets the mock fail once and then return a payload. The test proves retry behavior without sleeping or contacting a service.

## ⚠️ Common Mistakes

- Using `time.sleep()` in unit tests to prove retry behavior.
- Retrying forever because the test only covers the successful path.
- Printing full tokens, passwords, or customer payloads in exceptions.
- Catching every exception and hiding programming errors.
- Testing call count without checking the final behavior or error message.

## 💡 Reminder

Retry tests should be controlled stories: first this fails, then that succeeds, or every attempt fails safely.

## 🧼 Clean-Code Lens

- Keep retry count finite.
- Keep waiting/backoff calculations separate from the action being retried.
- Catch only expected temporary exceptions.
- Redact sensitive values before they reach errors or logs.
- Assert both behavior and safety properties.

## 🧪 Practice Tasks

1. Add a test for `attempts=0`.
2. Add a test for a response with the wrong `user_id`.
3. Add a third timeout before success and update the attempt count.
4. Write a pure function that returns planned backoff delays without sleeping.
5. Explain why the test checks that the raw token is not in the error message.

## ✅ Knowledge Check

1. What does `side_effect` simulate in the retry test?
2. Why should retry unit tests avoid real sleep calls?
3. What does token redaction protect?
4. Why should retry loops have a maximum attempt count?
5. Why should code catch `TimeoutError` instead of every possible exception?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  KEYWORDS: first failure, second success, controlled sequence
END

CHECK 2
BEGIN
  KEYWORDS: fast, deterministic, no flaky timing, separate backoff logic
END

CHECK 3
BEGIN
  KEYWORDS: secrets, logs, assertion output, privacy
END

CHECK 4
BEGIN
  KEYWORDS: finite failure, user feedback, no infinite loop
END

CHECK 5
BEGIN
  KEYWORDS: expected temporary failure, avoid hiding bugs, clear contract
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: unittest.mock side_effect](https://docs.python.org/3.14/library/unittest.mock.html#unittest.mock.Mock.side_effect)
- [Official Python 3.14 documentation: built-in exceptions](https://docs.python.org/3.14/library/exceptions.html)
- [Official Python 3.14 documentation: time](https://docs.python.org/3.14/library/time.html)
- [Official pytest documentation: raises](https://docs.pytest.org/en/stable/how-to/assert.html#assertions-about-expected-exceptions)

## 🧭 Takeaways

- `side_effect` is useful for deterministic failure stories.
- Retry tests should not depend on real services or real waiting.
- Error messages must not leak raw secrets.
- Exhaustion paths are as important as success-after-retry paths.
