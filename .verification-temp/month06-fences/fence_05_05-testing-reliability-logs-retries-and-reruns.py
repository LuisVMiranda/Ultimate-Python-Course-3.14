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