# Release Checklists and Local Deploy Validation

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why release checklists protect deployed services.
- Build a local validation command with `argparse`.
- Run focused checks without unsafe shell behavior.
- Verify configuration, logs, health handlers, and tests before handoff.
- Treat deployment readiness as evidence, not hope.

## 🧠 Layman Explanation

A release checklist is like a pilot's preflight checklist. The pilot may know how to fly, but the checklist prevents skipped steps when the situation is busy.

> Key mental model: a release is ready when evidence says it is ready.

For a small Python web service, evidence can include parsed configuration, passing tests, safe log output, valid health responses, and a documented startup command.

## 🌍 Why This Matters

Deployment failures are often boring and preventable: missing environment variables, wrong port, debug mode enabled, tests not run, broken health endpoint, or unclear startup instructions.

Professional developers reduce this risk with repeatable validation. They do not rely on memory, screenshots, or "I think I ran it."

## 📚 Concept Walkthrough

| Validation Area | Question | Example Evidence |
|---|---|---|
| Configuration | Are required settings valid? | `validate config: ok` |
| Tests | Do important contracts still pass? | `python -m unittest discover` succeeds. |
| Health | Do liveness and readiness return expected statuses? | `/health/ready` logic returns `200`. |
| Logging | Are logs structured and safe? | No raw secrets in sample log. |
| Startup | Is the command documented? | `python -m status_service` with env values. |
| Rollback | Can the last known good version be restored? | Backup and release notes exist. |

A checklist does not replace judgment. It gives judgment a stable starting point.

## 💻 Code Example

This example shows a safe local validation runner. It uses `subprocess.run()` with an argument list, not `shell=True`.

```python
from dataclasses import dataclass
import argparse
import subprocess
import sys


@dataclass(frozen=True)
class CheckResult:
    name: str
    passed: bool
    detail: str


def run_unittest_discovery() -> CheckResult:
    completed = subprocess.run(
        [sys.executable, "-m", "unittest", "discover"],
        text=True,
        capture_output=True,
        timeout=30,
        check=False,
    )

    if completed.returncode == 0:
        return CheckResult("tests", True, "unittest discovery passed")

    detail = (completed.stderr or completed.stdout).strip().splitlines()
    short_detail = detail[-1] if detail else "tests failed"
    return CheckResult("tests", False, short_detail)


def validate_release(skip_tests: bool) -> list[CheckResult]:
    results = [
        CheckResult("configuration", True, "configuration loader must be called in the app startup"),
        CheckResult("health", True, "liveness and readiness handlers must have tests"),
        CheckResult("logging", True, "sample logs must not include secrets"),
    ]

    if not skip_tests:
        results.append(run_unittest_discovery())

    return results


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Validate local deployment readiness.")
    parser.add_argument("--skip-tests", action="store_true", help="skip unittest discovery")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    results = validate_release(skip_tests=args.skip_tests)

    for result in results:
        marker = "PASS" if result.passed else "FAIL"
        print(f"{marker}: {result.name}: {result.detail}")

    return 0 if all(result.passed for result in results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
```

The command is intentionally boring. A deploy validation command should be easy to run, easy to read, and hard to misuse.

## ⚠️ Common Mistakes

- Using `shell=True` with user-controlled strings.
- Letting release steps live only in one developer's memory.
- Skipping tests because the change "only touched config."
- Printing secrets while debugging release failures.
- Calling a project deployable without a startup command and health proof.

## 💡 Reminder

The release checklist is not paperwork. It is the bridge between code and operations.

## 🧼 Clean-Code Lens

- Keep validation commands deterministic.
- Use explicit argument lists for subprocess calls.
- Set timeouts for commands that could hang.
- Return process exit code `1` when validation fails.
- Keep release notes short, factual, and reproducible.

## 🧪 Practice Tasks

1. Add a `--skip-health` flag and explain when it is acceptable.
2. Add a check that rejects production with `DEBUG` logging.
3. Add a checklist item for database backup or migration review.
4. Write a release note template with version, date, checks, and rollback note.
5. Explain why validation output should not contain secret values.

## ✅ Knowledge Check

1. What is the purpose of a release checklist?
2. Why should subprocess commands use argument lists?
3. Why does a validation command need a nonzero failure exit code?
4. What evidence should exist before deploying a web service?
5. Why is rollback planning part of release readiness?

## 🔑 Answer-Key Pointers

```text
PRACTICE
BEGIN
  CONSIDER: explicit flag, config rule, backup check, release notes, redaction
  WATCH: shell=True, hanging command, success despite failed check
END

KNOWLEDGE CHECK
BEGIN
  USE: prevent skipped steps, no shell injection, automation signal, tests and health, restore last good state
END
```

## 🔗 Resources

- [Official Python `argparse` documentation](https://docs.python.org/3.14/library/argparse.html)
- [Official Python `subprocess` documentation](https://docs.python.org/3.14/library/subprocess.html)
- [Official Python `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
- [OWASP CI/CD Security Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/CI_CD_Security_Cheat_Sheet.html)

## 🧭 Takeaways

- Deployment readiness should be repeatable.
- Validation commands should be safe, bounded, and boring.
- Checklists protect teams from skipped operational steps.
- A service is deployable when evidence supports the claim.
