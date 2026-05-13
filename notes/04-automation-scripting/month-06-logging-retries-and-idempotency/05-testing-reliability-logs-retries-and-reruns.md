# Testing Reliability: Logs, Retries, and Reruns

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Test that important log messages are emitted.
- Test retry behavior without depending on real time.
- Test idempotent rerun decisions with controlled inputs.
- Keep reliability tests focused on behavior instead of implementation trivia.

## 🧠 Layman Explanation

Reliability tests are rehearsals for bad days. They ask, "What happens if the first attempt fails?", "What happens if the script runs twice?", and "Will the log explain the problem?"

> Key mental model: a reliable script proves its recovery behavior before production needs it.

## 🌍 Why This Matters

Many beginner tests only cover the happy path. Automation needs tests for locks, missing files, stale backups, duplicate runs, and review-worthy output. These tests make scripts safer for job-market scenarios because they show the learner can handle operations reality.

| Behavior | Test Strategy | Why It Matters |
|---|---|---|
| Logging | `assertLogs` | Confirms review evidence exists |
| Retry | Fake operation | Avoids flaky real failures |
| Rerun | Same fingerprint twice | Prevents duplicate side effects |
| Failure | Controlled exception | Verifies clear status |

## 📚 Concept Walkthrough

Python's `unittest` includes `assertLogs`, which captures log records for a named logger. For retry tests, pass a fake operation that fails a known number of times. For idempotency tests, pass a stable fingerprint twice and verify the second run skips work.

The goal is not to test Python's logging module. The goal is to test your script's promise: it logs the right operational evidence and makes the right retry or skip decision.

## 💻 Code Example

```python
import logging
import unittest


class TemporaryFailure(Exception):
    pass


class FakeBackupProbe:
    def __init__(self, outcomes: list[str]) -> None:
        self.outcomes = outcomes
        self.calls = 0

    def run(self) -> str:
        outcome = self.outcomes[self.calls]
        self.calls += 1
        if outcome == "temporary-failure":
            raise TemporaryFailure("temporary backup lock")
        return outcome


def check_with_retry(probe: FakeBackupProbe, logger: logging.Logger, max_attempts: int = 3) -> str:
    for attempt in range(1, max_attempts + 1):
        try:
            result = probe.run()
            logger.info("backup probe succeeded on attempt %s", attempt)
            return result
        except TemporaryFailure:
            logger.warning("backup probe temporary failure on attempt %s", attempt)
            if attempt == max_attempts:
                logger.error("backup probe failed after %s attempts", max_attempts)
                raise
    raise RuntimeError("unreachable retry state")


class ReliabilityTests(unittest.TestCase):
    def test_retry_logs_warning_then_success(self) -> None:
        logger = logging.getLogger("backup_check.lesson05")
        probe = FakeBackupProbe(["temporary-failure", "ok"])

        with self.assertLogs("backup_check.lesson05", level="INFO") as captured:
            result = check_with_retry(probe, logger)

        self.assertEqual(result, "ok")
        self.assertEqual(probe.calls, 2)
        self.assertIn("WARNING:backup_check.lesson05:backup probe temporary failure on attempt 1", captured.output)
        self.assertIn("INFO:backup_check.lesson05:backup probe succeeded on attempt 2", captured.output)

    def test_final_temporary_failure_is_raised(self) -> None:
        logger = logging.getLogger("backup_check.lesson05")
        probe = FakeBackupProbe(["temporary-failure", "temporary-failure", "temporary-failure"])

        with self.assertLogs("backup_check.lesson05", level="WARNING") as captured:
            with self.assertRaises(TemporaryFailure):
                check_with_retry(probe, logger)

        self.assertIn("ERROR:backup_check.lesson05:backup probe failed after 3 attempts", captured.output)


if __name__ == "__main__":
    unittest.main()
```

This test does not wait for real seconds. It verifies the retry loop, the attempt count, and the emitted operational evidence.

## ⚠️ Common Mistakes

- Testing only that a function returns `True`, while ignoring the failure evidence.
- Making tests sleep for real backoff delays.
- Asserting exact timestamps that change every run.
- Mocking so much that the test no longer resembles the script's real behavior.
- Forgetting to test the second run after a successful first run.

## 💡 Reminder

Reliability tests should make bad conditions predictable, fast, and reviewable.

## 🧼 Clean-Code Lens

- Inject fake operations, clocks, and file roots.
- Capture logs by logger name.
- Assert behavior: attempts, status, output, and safe messages.
- Avoid tests that depend on the current clock or machine-specific folders.
- Keep one reliability scenario per test.

## 🧪 Practice Tasks

1. Add a test for success on the first attempt.
2. Add a fake permanent failure and prove it is not retried.
3. Add an idempotency test that skips a duplicate fingerprint.
4. Explain why exact wall-clock timestamps make fragile tests.
5. Add a log assertion that confirms no email address appears.

## ✅ Knowledge Check

1. What does `assertLogs` capture?
2. Why is a fake operation useful for retry tests?
3. Why should retry tests avoid real sleeping?
4. What behavior should a rerun test prove?
5. Why should log tests focus on useful evidence, not every word?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: named logger records, controlled failure, fast tests, skip duplicate side effects, behavior over wording
  WATCH: do not test Python internals instead of script promises
END

PRACTICE
BEGIN
  CONSIDER: first outcome ok, permanent exception, same hash, injected time, redaction check
  WATCH: assertions should stay stable across machines
END
```

## 🔗 Resources

- [Official Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
- [Official Python 3.14 `logging` documentation](https://docs.python.org/3.14/library/logging.html)
- [Official Python 3.14 `unittest.mock` documentation](https://docs.python.org/3.14/library/unittest.mock.html)

## 🧭 Takeaways

- Reliability tests should cover logs, retries, failures, and reruns.
- Fake operations make failure paths deterministic.
- Good tests prove what future maintainers will need during incidents.
